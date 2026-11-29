import os
import re
import difflib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

try:
    import pytesseract
except ImportError:
    pytesseract = None

from config import Config
from models import Medicine

# Configure pytesseract binary if it exists
if pytesseract:
    tesseract_candidate = Config.TESSERACT_PATH
    if os.path.exists(tesseract_candidate):
        pytesseract.pytesseract.tesseract_cmd = tesseract_candidate

def preprocess_image(image_path: str) -> np.ndarray:
    """Preprocess image with OpenCV: grayscale, denoise, adaptive thresholding."""
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Could not read image file.")

    # Resize if very large for faster & cleaner OCR
    height, width = img.shape[:2]
    max_dim = 1600
    if max(height, width) > max_dim:
        scale = max_dim / max(height, width)
        img = cv2.resize(img, (int(width * scale), int(height * scale)), interpolation=cv2.INTER_AREA)

    # 1. Grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 2. Denoise
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)

    # 3. Adaptive Thresholding / Contrast Enhancement
    # CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    contrast_enhanced = clahe.apply(denoised)

    # Otsu thresholding for high contrast text
    _, thresh = cv2.threshold(contrast_enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return thresh

def clean_ocr_text(raw_text: str) -> list[str]:
    """Extract clean words and phrases that look like medicine names."""
    if not raw_text:
        return []
    
    # Clean non-alphanumeric noise except hyphens and spaces
    lines = raw_text.splitlines()
    candidates = []
    
    # Common words on medicine packets to ignore
    noise_words = {
        'tablet', 'tablets', 'capsule', 'capsules', 'syrup', 'strip', 'mg', 'ml', 'g', 'ip', 'bp', 'usp',
        'store', 'below', 'keep', 'out', 'of', 'reach', 'children', 'batch', 'mfg', 'exp', 'date',
        'mrp', 'incl', 'all', 'taxes', 'manufactured', 'india', 'by', 'for', 'ltd', 'pvt', 'pharmaceuticals',
        'composition', 'each', 'contains', 'uncoated', 'film', 'coated', 'colour', 'titanium', 'dioxide'
    }

    for line in lines:
        line_clean = re.sub(r'[^a-zA-Z0-9\s\-]', ' ', line).strip()
        if len(line_clean) < 3:
            continue
        
        # Check single words and 2-word combinations
        words = line_clean.split()
        for w in words:
            w_lower = w.lower()
            if len(w) >= 3 and w_lower not in noise_words and not w.isdigit():
                candidates.append(w)
        
        if len(words) >= 2:
            phrase = f"{words[0]} {words[1]}"
            if len(phrase) >= 5 and words[0].lower() not in noise_words:
                candidates.append(phrase)

    # Deduplicate while preserving order
    seen = set()
    unique_candidates = []
    for c in candidates:
        c_lower = c.lower()
        if c_lower not in seen:
            seen.add(c_lower)
            unique_candidates.append(c)

    return unique_candidates

def match_medicines_from_text(candidates: list[str]) -> list[dict]:
    """Match candidates against Medicine database using fuzzy matching and exact substrings."""
    all_medicines = Medicine.query.filter_by(is_published=True).all()
    results = []
    seen_med_ids = set()

    for med in all_medicines:
        best_score = 0
        best_matched_term = ""

        # Test against medicine name, brand name, generic name
        targets = [
            (med.name, 1.0),
            (med.brand_name, 0.95),
            (med.generic_name, 0.9)
        ]

        for cand in candidates:
            cand_lower = cand.lower()
            for target_val, weight in targets:
                target_lower = target_val.lower()
                
                # Direct substring match
                if cand_lower in target_lower or target_lower in cand_lower:
                    score = 90.0 * weight
                else:
                    # Fuzzy ratio
                    ratio = difflib.SequenceMatcher(None, cand_lower, target_lower).ratio()
                    score = (ratio * 100) * weight
                
                if score > best_score:
                    best_score = score
                    best_matched_term = cand

        if best_score >= 50 and med.id not in seen_med_ids:
            seen_med_ids.add(med.id)
            results.append({
                "medicine": med,
                "confidence": round(best_score, 1),
                "matched_term": best_matched_term
            })

    # Sort by confidence descending
    results.sort(key=lambda x: x["confidence"], reverse=True)
    return results

def process_medicine_image(image_path: str) -> dict:
    """Complete OCR pipeline: OpenCV preprocess -> Tesseract -> Text candidates & Matches."""
    tesseract_available = False
    raw_text = ""
    error_message = None

    try:
        # Preprocess with OpenCV
        processed_mat = preprocess_image(image_path)
        processed_pil = Image.fromarray(processed_mat)

        if pytesseract:
            try:
                # Use standard LSTM OCR engine mode 3
                raw_text = pytesseract.image_to_string(processed_pil, config='--oem 3 --psm 11')
                tesseract_available = True
            except (pytesseract.TesseractNotFoundError, Exception) as te:
                error_message = f"Tesseract engine not ready or binary missing: {str(te)}"
        else:
            error_message = "pytesseract library not available"
    except Exception as e:
        error_message = f"Image processing error: {str(e)}"

    candidates = clean_ocr_text(raw_text)
    matches = match_medicines_from_text(candidates) if candidates else []

    return {
        "success": bool(candidates or matches),
        "raw_text": raw_text,
        "candidates": candidates[:8], # top 8 tappable chips
        "matches": matches[:6],
        "tesseract_available": tesseract_available,
        "error_message": error_message
    }

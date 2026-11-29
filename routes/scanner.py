import os
import uuid
import base64
from pathlib import Path
from flask import Blueprint, render_template, request, jsonify, url_for, current_app
from werkzeug.utils import secure_filename
from extensions import db
from models import ScanHistory, Medicine
from services.ocr_service import process_medicine_image
from services.barcode_service import lookup_medicine_by_barcode
from services.language_service import get_current_language, t

scanner_bp = Blueprint('scanner', __name__, url_prefix='/scanner')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'webp', 'bmp'}

@scanner_bp.route('/photo')
def photo_scanner():
    lang = get_current_language()
    auto_upload = request.args.get('upload', '0') == '1'
    return render_template('photo_scanner.html', current_lang=lang, auto_upload=auto_upload)

@scanner_bp.route('/photo/analyze', methods=['POST'])
def analyze_photo():
    lang = get_current_language()
    upload_dir = Path(current_app.config['UPLOAD_FOLDER'])
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    saved_filename = None
    file_path = None

    # 1. Direct file upload
    if 'image' in request.files and request.files['image'].filename:
        file = request.files['image']
        if allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            saved_filename = f"scan_{uuid.uuid4().hex[:12]}.{ext}"
            file_path = upload_dir / saved_filename
            file.save(str(file_path))
    
    # 2. Base64 camera capture
    elif request.is_json and 'image_base64' in request.json:
        data_url = request.json['image_base64']
        if ',' in data_url:
            header, encoded = data_url.split(',', 1)
        else:
            encoded = data_url
        img_bytes = base64.b64decode(encoded)
        saved_filename = f"cam_{uuid.uuid4().hex[:12]}.jpg"
        file_path = upload_dir / saved_filename
        with open(file_path, 'wb') as f:
            f.write(img_bytes)

    if not file_path or not file_path.exists():
        return jsonify({
            "success": False,
            "message": "No valid image provided for scanning.",
            "candidates": [],
            "matches": []
        }), 400

    # Execute OCR and matching
    ocr_result = process_medicine_image(str(file_path))
    
    serialized_matches = []
    top_match_id = None

    for m in ocr_result.get('matches', []):
        med = m['medicine']
        if not top_match_id:
            top_match_id = med.id
        serialized_matches.append({
            "id": med.id,
            "name": med.get_localized_name(lang),
            "brand": med.brand_name,
            "generic": med.generic_name,
            "dosage_form": med.dosage_form,
            "strength": med.strength,
            "image_url": med.image_url,
            "confidence": m['confidence'],
            "matched_term": m['matched_term'],
            "url": url_for('medicine.details', medicine_id=med.id)
        })

    # Log scan anonymously
    try:
        status = 'success' if serialized_matches else ('unclear' if not ocr_result.get('raw_text') else 'not_found')
        scan_log = ScanHistory(
            scan_type='photo',
            scanned_value=None,
            detected_text=ocr_result.get('raw_text', '')[:500],
            matched_medicine_id=top_match_id,
            image_path=f"uploads/{saved_filename}",
            status=status
        )
        db.session.add(scan_log)
        db.session.commit()
    except Exception:
        db.session.rollback()

    return jsonify({
        "success": bool(ocr_result.get('candidates') or serialized_matches),
        "raw_text": ocr_result.get('raw_text', ''),
        "candidates": ocr_result.get('candidates', []),
        "matches": serialized_matches,
        "image_url": url_for('static', filename=f"uploads/{saved_filename}"),
        "tesseract_available": ocr_result.get('tesseract_available', False),
        "error_message": ocr_result.get('error_message')
    })

@scanner_bp.route('/barcode')
def barcode_scanner():
    lang = get_current_language()
    return render_template('barcode_scanner.html', current_lang=lang)

@scanner_bp.route('/barcode/lookup', methods=['GET', 'POST'])
def lookup_barcode():
    code = request.args.get('barcode', '').strip()
    if not code:
        code = request.form.get('barcode', '').strip()
    if not code and request.is_json:
        code = request.json.get('barcode', '').strip()

    result = lookup_medicine_by_barcode(code, user_id=None, log_scan=True)

    if result['found'] and result['medicine']:
        med = result['medicine']
        return jsonify({
            "found": True,
            "medicine_id": med.id,
            "name": med.name,
            "image_url": med.image_url,
            "url": url_for('medicine.details', medicine_id=med.id),
            "message": result['message']
        })
    else:
        return jsonify({
            "found": False,
            "message": result['message']
        }), 404

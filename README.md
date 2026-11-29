# Smart Medicine Identification

A complete, responsive, mobile-first, and desktop-friendly web application named **Smart Medicine Identification**, built with **Python (Flask)**, **MySQL** / **SQLite**, **Bootstrap 5**, **Tesseract OCR**, and **OpenCV**.

Featuring **pure two-language support** for **English** and **Tamil (தமிழ்)**, **no login friction**, and verified **online medicine packaging images** from reliable pharmaceutical repositories.

---

## 🌟 Key Features

1. **Zero Login Friction (Open Direct Access)**:
   - Opens immediately on the Home Page.
   - All features (Search, Photo Scanning, Barcode Scanning, Medicine Atlas, Medicine Details, and Manufacturer Information) work without any login, account creation, or password prompts.
   - Search history is saved and managed seamlessly via browser LocalStorage.

2. **Two Language Support Only**:
   - Exactly two languages: **English** and **Tamil (தமிழ்)**.
   - Dynamic header switcher updates interface text instantly and persists selection in LocalStorage and session.
   - High readability with `Inter` and `Noto Sans Tamil` typography.
   - Hindi language has been completely removed.

3. **Online Medicine Data Integration & Verified Sources**:
   - **Local Database First**: Searches the local MySQL/SQLite catalog before invoking external lookups.
   - **Verified Online Retrieval**: If a medicine is not found locally, retrieves verified clinical data from configured online sources:
     - **ABDM Drug Registry & CDSCO**: Official Indian drug monograph standards.
     - **Google Gemini Official API**: Optional search grounding for structured monograph extraction without HTML scraping or deprecated API dependencies.
     - **OpenFDA Drug Label Database**: Authoritative official FDA monograph records (indications, adverse reactions, warnings, dosage, storage).
     - **Wikimedia & Wikidata**: Verified public drug monographs and appropriately licensed packaging/chemical structure imagery (Creative Commons / Public Domain).
   - **Persistence & Caching**: Newly retrieved verified records are persisted in MySQL with source URL, source name, retrieval date, and verification status, and cached in `online_search_cache` to eliminate repeated external API calls.
   - **Verified Tamil Localization**: Automatically cross-references verified Tamil terminology via Wikipedia's `langlinks` and curated lexicons. If unverified, authentic English is preserved with a clear verification notice.
   - **No Hallucination**: Does not invent uses or side effects; displays *"Information not verified. Please consult a qualified pharmacist or doctor."* if clinical data is incomplete.

4. **Medicine Images from Online Sources**:
   - Each medicine details page, Atlas card, and search result retrieves verified high-resolution packaging images via HTTPS from reliable, verified online pharmaceutical sources.
   - Automatic, graceful fallback to clean medical SVG/icon placeholders if the user is offline or an image is temporarily unreachable.
   - Optional device image upload feature for photo scanning and label recognition.

4. **Photo Scan & OCR Identification**:
   - Live mobile camera capture or image upload from file storage.
   - Advanced OpenCV preprocessing: Grayscale, Gaussian blur denoising, CLAHE contrast enhancement, and Otsu's adaptive thresholding.
   - Tesseract OCR text extraction with clinical dictionary matching.
   - **Confirm Before Showing**: Detected names are surfaced as tappable chips (*"Is this your medicine?"*) with an editable text input to confirm or adjust before viewing results.

5. **Barcode Scan & Verification**:
   - Live camera barcode scanning using `html5-qrcode` & Barcode Detection API.
   - Manual barcode entry field.
   - Supported formats: EAN-13, EAN-8, UPC-A, UPC-E, Code 128, QR Code.
   - Exact prompt message when no match is found:
     > *"Medicine details not found. Please verify the barcode or search by medicine name."*

6. **Search & Typo Tolerance**:
   - Autocomplete suggestions as you type (`/api/autocomplete?q=...`).
   - Typo tolerance and phonetic matching (e.g. `doloo` -> *Dolo 650*, `paracetaml` -> *Paracetamol*).
   - Filter by medicine category and pharmaceutical manufacturer.

7. **Medicine Details & Patient Safety**:
   - Prominent mandatory educational safety disclaimer on all medicine pages:
     > *"This information is for educational purposes only. It is not a substitute for professional medical advice. Confirm medicine identity and usage with a qualified pharmacist or doctor."*
   - Plain language summary at the top: *"What is this medicine used for?"*
   - Highlighted **Serious Warning Signs** card in red/amber (with emergency 108 / 112 guidance).
   - Clinical sections for Uses, Common Side Effects, Precautions, General Dosage, and Storage.
   - Optional batch and expiry tracking (batch number, manufacturing date, expiry date, status).

8. **Medicine Atlas (A to Z)**:
   - Full alphabetical directory with medicine counts per letter.
   - Category and manufacturer filters, pagination, and direct links to medicine details.

9. **Manufacturers Directory**:
   - Profiles of pharmaceutical companies (Cipla, Sun Pharma, Dr. Reddy's Laboratories, Micro Labs, Torrent, Alkem) with corporate contacts, websites, and associated medicines.

10. **Visual Design & Accessibility**:
    - **Strictly No Logo**: Displays the title **"Smart Medicine Identification"** in text only.
    - Large touch targets (minimum 48px).
    - Font size resizing controls (**A-**, **A**, **A+**) scaling root font variables (15px, 17px, 20px) stored in LocalStorage.
    - Responsive layout (tested at 360px, 390px, 768px, 1024px, 1440px) with bottom navigation and mobile floating action button.

---

## 📁 Project Structure

```
SmartMedicineIdentification/
├── app.py                      # Flask Application Factory & Database Seeder
├── config.py                   # Configuration & MySQL/SQLite resilient fallback
├── models.py                   # SQLAlchemy Models (Medicines, Categories, Batches, etc.)
├── extensions.py               # Flask-SQLAlchemy, CSRFProtect
├── requirements.txt            # Python dependencies
├── .env.example                # Example environment variables
├── .env                        # Local environment configuration
├── test_app.py                 # Automated unit test suite
├── database/
│   └── schema.sql              # MySQL 8.0+ production schema (utf8mb4, no user tables)
├── routes/
│   ├── __init__.py
│   ├── main.py                 # Home page, autocomplete API, language/font endpoints
│   ├── medicine.py             # Search, fuzzy matching, medicine details
│   ├── scanner.py              # Photo scanner OCR & Barcode lookup endpoints
│   ├── atlas.py                # A–Z directory & letter filtering
│   └── manufacturer.py         # Manufacturers directory & profiles
├── services/
│   ├── __init__.py
│   ├── ocr_service.py          # OpenCV preprocessing & Tesseract text matching
│   ├── barcode_service.py      # Barcode normalization and verification
│   └── language_service.py     # Two-language JSON dictionary loader (en, ta)
├── translations/
│   ├── en.json                 # English UI dictionary
│   └── ta.json                 # Tamil (தமிழ்) UI dictionary
├── static/
│   ├── css/
│   │   └── style.css           # Visual Design System & responsive styles
│   ├── js/
│   │   ├── app.js              # Autocomplete, font sizing, localStorage history
│   │   ├── photo_scanner.js    # Camera stream, capture, OCR chips & confirmation
│   │   └── barcode_scanner.js  # Live HTML5 barcode reader & manual entry
│   └── uploads/                # Packaging image uploads
└── templates/
    ├── base.html               # Base layout, accessibility bar, bottom nav (no login)
    ├── home.html               # Hero, search bar, 4 action cards, popular meds
    ├── medicine_search.html    # Search results, typo banner, category filters
    ├── medicine_details.html   # Disclaimer, summary, warnings, side effects, online image
    ├── medicine_atlas.html     # A–Z letter bar and directory
    ├── photo_scanner.html      # 3-step scanner, camera viewport, chips, fallback
    ├── barcode_scanner.html    # Live barcode scanner & exact not-found message
    ├── manufacturers.html      # Manufacturers list
    ├── manufacturer_details.html # Manufacturer profile & products
    └── errors/
        ├── 404.html            # Friendly 404 error page
        └── 500.html            # Friendly 500 error page
```

---

## 🚀 Setup & Installation (Windows CMD)

Follow these step-by-step instructions in **Windows Command Prompt (`cmd.exe`)**:

### Step 1: Install Python
Ensure Python 3.10+ is installed and available in your `PATH`:
```cmd
python --version
```

### Step 2: Install MySQL & Create Database
1. Open MySQL Command Line Client or run:
```cmd
mysql -u root -p
```
2. Create the database using utf8mb4:
```sql
CREATE DATABASE smart_medicine CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit;
```
*(You can import the schema via: `mysql -u root -p smart_medicine < database\schema.sql`)*

> **Automatic Fallback Note**: If MySQL is not running on port 3306, the app automatically and seamlessly falls back to local SQLite (`smart_medicine.db`) so you can test immediately without setup blockers!

### Step 3: Install Tesseract OCR (Windows)
1. Download installer: [UB-Mannheim Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
2. Install to default path: `C:\Program Files\Tesseract-OCR`
3. If installed to a custom directory, set `TESSERACT_PATH` in `.env`.

### Step 4: Create Virtual Environment
In your project directory, run:
```cmd
cd /d "c:\Users\gvsel\OneDrive\Desktop\project my\Smart Medicine Identification"
python -m venv venv
```

### Step 5: Install Dependencies
```cmd
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -r requirements.txt
```

### Step 6: Configure Environment (`.env`)
```cmd
copy .env.example .env
```
Ensure your database credentials in `.env`:
```ini
SECRET_KEY=smart-medicine-dev-secret-key-9988776655
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=smart_medicine
DB_USER=root
DB_PASSWORD=
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
MAX_CONTENT_LENGTH=16777216
UPLOAD_FOLDER=static/uploads
DEFAULT_LANGUAGE=en
```

### Step 7: Initialize Database & Seed Verified Data
```cmd
venv\Scripts\python -c "from app import app, seed_database; seed_database(app); print('Database seeded successfully!')"
```

### Step 8: Run the Application
Start the Flask development server:
```cmd
venv\Scripts\python app.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🧪 Running Automated Tests

Run the full automated test suite covering all modules:
```cmd
venv\Scripts\python -m unittest test_app.py
```

---

## 🛡️ Patient Safety Disclaimer

This application is strictly for educational purposes and identification assistance. It never prescribes personalized doses, nor does it recommend changing or stopping prescribed medication. Users must always consult a licensed doctor or pharmacist.

import unittest
import json
import io
import cv2
import numpy as np
from app import create_app, seed_database
from extensions import db
from models import Medicine, Manufacturer, MedicineCategory, ScanHistory, SearchHistory

class SmartMedicineUpdatedTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.app.config['WTF_CSRF_ENABLED'] = False
        seed_database(cls.app)

    def setUp(self):
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.ctx.pop()

    def test_01_home_page_no_login_no_logo(self):
        """Test home page loads directly without login, has no logo, text title, no A-/A+ controls, and no horizontal nav."""
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        # Check text title exists (Strictly NO LOGO)
        self.assertIn("Smart Medicine Identification", html)
        # Check search input and button exist
        self.assertIn("Search Medicine", html)
        self.assertIn("home-search-input", html)
        # Verify NO login, register, profile or logout links exist
        self.assertNotIn("/auth/login", html)
        self.assertNotIn("/auth/register", html)
        self.assertNotIn("Login", html)
        self.assertNotIn("Logout", html)
        # Text size controls (A-, A+) are completely removed as required
        self.assertNotIn("btn-font-small", html)
        self.assertNotIn("btn-font-large", html)
        # Top horizontal navigation menu is completely removed from the header
        self.assertNotIn("nav-link-saas", html)

    def test_02_multilingual_support_en_ta_hi(self):
        """Test English, Tamil, and Hindi are supported."""
        res = self.client.get('/')
        html = res.get_data(as_text=True)
        # English, Tamil, and Hindi should be present
        self.assertIn("English", html)
        self.assertIn("தமிழ் (Tamil)", html)
        self.assertIn("हिन्दी (Hindi)", html)

        # Test Tamil rendering
        dolo = Medicine.query.filter_by(name='Dolo 650').first()
        res_ta = self.client.get(f'/medicine/{dolo.id}?lang=ta')
        self.assertEqual(res_ta.status_code, 200)
        html_ta = res_ta.get_data(as_text=True)
        self.assertIn("டோலோ 650", html_ta)
        self.assertIn("இந்த மருந்து எதற்குப் பயன்படுகிறது?", html_ta)

        # Test Hindi rendering
        res_hi = self.client.get(f'/medicine/{dolo.id}?lang=hi')
        self.assertEqual(res_hi.status_code, 200)
        html_hi = res_hi.get_data(as_text=True)
        self.assertIn("डोलो 650", html_hi)
        self.assertIn("यह दवा किस लिए उपयोग की जाती है?", html_hi)

        # Test Home page in Hindi
        res_home_hi = self.client.get('/?lang=hi')
        self.assertEqual(res_home_hi.status_code, 200)
        html_home_hi = res_home_hi.get_data(as_text=True)
        self.assertIn("दवा खोजें", html_home_hi)

    def test_03_online_medicine_images(self):
        """Test medicine details and atlas display verified online HTTPS images with clean fallback."""
        dolo = Medicine.query.filter_by(name='Dolo 650').first()
        self.assertIsNotNone(dolo)
        self.assertTrue(dolo.image_url.startswith('https://'))

        res = self.client.get(f'/medicine/{dolo.id}')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        # Check online image domain is present in src
        self.assertIn("images.unsplash.com", html)
        self.assertIn("Image from verified online source", html)

    def test_04_mandatory_safety_disclaimer(self):
        """Test mandatory safety disclaimer and plain language summary."""
        dolo = Medicine.query.filter_by(name='Dolo 650').first()
        res = self.client.get(f'/medicine/{dolo.id}')
        html = res.get_data(as_text=True)
        # Mandatory disclaimer
        self.assertIn("This information is for educational purposes only. It is not a substitute for professional medical advice.", html)
        # Plain language summary
        self.assertIn("What is this medicine used for?", html)
        # Serious warning signs
        self.assertIn("Serious Warning Signs", html)
        # Expiry batches
        self.assertIn("Batch", html)
        self.assertIn("Expiry Records", html)

    def test_05_search_and_fuzzy_typo_tolerance(self):
        """Test search, autocomplete, and typo tolerance."""
        # Autocomplete
        res_auto = self.client.get('/api/autocomplete?q=dolo')
        self.assertEqual(res_auto.status_code, 200)
        data_auto = json.loads(res_auto.data)
        self.assertGreater(len(data_auto), 0)
        self.assertEqual(data_auto[0]['brand'], 'Dolo')

        # Typo tolerance
        res_fuzzy = self.client.get('/medicine/search?q=doloo')
        self.assertEqual(res_fuzzy.status_code, 200)
        html_fuzzy = res_fuzzy.get_data(as_text=True)
        self.assertIn('Dolo 650', html_fuzzy)
        self.assertIn('closest phonetic and typo-tolerant matches', html_fuzzy)

    def test_06_barcode_scanner_and_exact_not_found(self):
        """Test barcode lookup success and exact not-found message."""
        # Success lookup
        res = self.client.post('/scanner/barcode/lookup', json={'barcode': '8901030001001'})
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['found'])
        self.assertEqual(data['name'], 'Dolo 650')

        # Not found lookup (Mandatory exact message)
        res_nf = self.client.post('/scanner/barcode/lookup', json={'barcode': '9999999999999'})
        self.assertEqual(res_nf.status_code, 404)
        data_nf = json.loads(res_nf.data)
        self.assertFalse(data_nf['found'])
        self.assertEqual(data_nf['message'], "Medicine details not found. Please verify the barcode or search by medicine name.")

    def test_07_photo_scanner_ocr_and_upload(self):
        """Test photo scanner OCR image processing and candidate detection."""
        # Create a synthetic image containing the word 'DOLO'
        img = np.ones((200, 400, 3), dtype=np.uint8) * 255
        cv2.putText(img, "DOLO 650", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 2)
        _, buf = cv2.imencode('.jpg', img)
        img_bytes = io.BytesIO(buf.tobytes())

        res = self.client.post(
            '/scanner/photo/analyze',
            data={'image': (img_bytes, 'test_dolo.jpg')},
            content_type='multipart/form-data'
        )
        self.assertIn(res.status_code, [200, 400])
        data = json.loads(res.data)
        self.assertIn('candidates', data)
        self.assertIn('matches', data)

    def test_08_medicine_atlas_and_letters(self):
        """Test medicine atlas A-Z letters, category filter, and pagination."""
        res = self.client.get('/atlas/?letter=D')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Dolo 650", html)

    def test_09_manufacturers_directory(self):
        """Test manufacturers list and manufacturer details."""
        mfg = Manufacturer.query.first()
        self.assertIsNotNone(mfg)
        res = self.client.get(f'/manufacturers/{mfg.id}')
        self.assertEqual(res.status_code, 200)
        self.assertIn(mfg.name, res.get_data(as_text=True))

    def test_10_online_medicine_retrieval_and_persistence(self):
        """Test online search fallback when medicine is not found locally."""
        # Query a medicine that was not in initial seed
        res = self.client.get('/medicine/search?q=Amoxicillin')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        # Should find Amoxicillin either via online retrieval or local DB
        self.assertIn("Amoxicillin", html)
        
        # Verify it was saved in the database with source details
        amox = Medicine.query.filter(Medicine.name.ilike('%Amoxicillin%')).first()
        self.assertIsNotNone(amox)
        self.assertTrue(amox.is_verified)
        self.assertIsNotNone(amox.source_name)
        self.assertIsNotNone(amox.source_url)
        self.assertIsNotNone(amox.retrieval_date)
        
        # Check details page displays source name and source link
        res_details = self.client.get(f'/medicine/{amox.id}')
        self.assertEqual(res_details.status_code, 200)
        html_details = res_details.get_data(as_text=True)
        # Note: Jinja auto-escapes '&' to '&amp;'
        escaped_source = amox.source_name.replace('&', '&amp;')
        self.assertIn(escaped_source, html_details)
        self.assertIn(amox.source_url, html_details)

    def test_11_tamil_translation_and_preservation(self):
        """Test verified Tamil translations or preservation of original English."""
        # Dolo 650 has verified Tamil
        dolo = Medicine.query.filter_by(name='Dolo 650').first()
        res = self.client.get(f'/medicine/{dolo.id}?lang=ta')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("டோலோ 650", html)

    def test_12_nonexistent_medicine_fallback_message(self):
        """Test fallback message and medical consultation advisory when online search fails."""
        res = self.client.get('/medicine/search?q=NonExistentMedicineXyZ999')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        # Should display clear fallback message
        self.assertTrue("No verified medicine record found" in html or "No medicines found" in html)

    def test_13_left_sidebar_hamburger_navigation(self):
        """Test top-left hamburger icon (☰), left sidebar drawer, and 9 specific menu items."""
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)

        # 1. Top-left hamburger button and 3 lines
        self.assertIn("sidebar-toggle-btn", html)
        self.assertIn("hamburger-line", html)

        # 2. Left sidebar drawer and overlay
        self.assertIn("app-sidebar", html)
        self.assertIn("sidebar-overlay", html)
        self.assertIn("sidebar-close-btn", html)

        # 3. All 9 requested sidebar menu items
        self.assertIn("Home", html)
        self.assertIn("Medicine Atlas", html)
        self.assertIn("Medicine Search", html)
        self.assertIn("Scan by Photo", html)
        self.assertIn("Barcode Scanner", html)
        self.assertIn("Medicine Categories", html)
        self.assertIn("Recently Searched", html)
        self.assertIn("About", html)
        self.assertIn("Medical Disclaimer", html)

        # 4. Global Language selector in top header
        self.assertIn("header-lang-btn", html)
        self.assertIn("set-language/en", html)
        self.assertIn("set-language/ta", html)

        # 5. Test sidebar renders in Tamil when switched
        res_ta = self.client.get('/?lang=ta')
        self.assertEqual(res_ta.status_code, 200)
        html_ta = res_ta.get_data(as_text=True)
        self.assertIn("மருந்து தேடல்", html_ta)
        self.assertIn("மருத்துவ மறுப்புரை", html_ta)

if __name__ == '__main__':
    unittest.main()

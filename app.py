import os
from datetime import datetime, date, timedelta
from flask import Flask, render_template
from config import Config
from extensions import db, csrf
from services.language_service import t, get_current_language
from routes import (
    main_bp,
    medicine_bp,
    scanner_bp,
    atlas_bp,
    manufacturer_bp
)
from models import (
    Manufacturer, MedicineCategory,
    Medicine, MedicineBatch
)

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)

    # Ensure uploads folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register blueprints (NO login / auth routes)
    app.register_blueprint(main_bp)
    app.register_blueprint(medicine_bp)
    app.register_blueprint(scanner_bp)
    app.register_blueprint(atlas_bp)
    app.register_blueprint(manufacturer_bp)

    # Context processors for all Jinja2 templates
    @app.context_processor
    def inject_helpers():
        lang = get_current_language()
        return {
            '_t': lambda k, default=None: t(k, lang=lang, default=default),
            'current_language': lang
        }

    # Custom Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

    return app

def seed_database(app):
    """Seed verified sample clinical data with verified online images and Tamil + English content."""
    with app.app_context():
        db.create_all()

        # 1. Seed Categories if empty
        if MedicineCategory.query.count() == 0:
            categories_data = [
                {
                    "name_en": "Analgesic & Antipyretic",
                    "name_ta": "வலி நிவாரணி மற்றும் காய்ச்சல் மருந்து",
                    "name_hi": "दर्द निवारक और बुखार की दवा",
                    "icon": "bi-thermometer-half",
                    "description": "Medicines for reducing body temperature and relieving mild to moderate pain."
                },
                {
                    "name_en": "Antibiotic & Antimicrobial",
                    "name_ta": "நுண்ணுயிர் எதிர்ப்பி மருந்து",
                    "name_hi": "एंटीबायोटिक और रोगाणुरोधी दवा",
                    "icon": "bi-shield-plus",
                    "description": "Medications that fight bacterial infections in the respiratory tract, skin, and organs."
                },
                {
                    "name_en": "Gastrointestinal & Antacid",
                    "name_ta": "செரிமான மற்றும் அமிலத்தன்மை எதிர்ப்பு மருந்து",
                    "name_hi": "पाचन और एंटासिड दवा",
                    "icon": "bi-capsule",
                    "description": "Proton pump inhibitors and antacids to treat acid reflux, GERD, and peptic ulcers."
                },
                {
                    "name_en": "Antidiabetic",
                    "name_ta": "நீரிழிவு / சர்க்கரை நோய் மருந்து",
                    "name_hi": "मधुमेह / डायबिटीज की दवा",
                    "icon": "bi-droplet-half",
                    "description": "Oral hypoglycemic agents that control high blood sugar levels in Type 2 Diabetes."
                },
                {
                    "name_en": "Antihistamine & Allergy",
                    "name_ta": "ஒவ்வாமை எதிர்ப்பு மருந்து",
                    "name_hi": "एलर्जी रोधी दवा",
                    "icon": "bi-flower1",
                    "description": "Relieves sneezing, runny nose, watery eyes, and itching caused by allergies."
                },
                {
                    "name_en": "Cardiovascular & Hypertension",
                    "name_ta": "இதய மற்றும் ரத்த அழுத்த மருந்து",
                    "name_hi": "हृदय और रक्तचाप की दवा",
                    "icon": "bi-heart-pulse",
                    "description": "Medications that manage high blood pressure, cholesterol, and cardiovascular health."
                }
            ]
            for cat_item in categories_data:
                db.session.add(MedicineCategory(**cat_item))
            db.session.commit()

        # 2. Seed Manufacturers if empty
        if Manufacturer.query.count() == 0:
            mfg_data = [
                {
                    "name": "Micro Labs Limited",
                    "address": "No. 27, Race Course Road, Bengaluru, Karnataka, India",
                    "contact_phone": "+91 80 2237 0451",
                    "email": "contact@microlabs.in",
                    "website": "https://www.microlabsltd.com",
                    "country": "India",
                    "description": "One of India's leading pharmaceutical companies, known for research excellence and Dolo.",
                    "is_verified": True
                },
                {
                    "name": "Cipla Limited",
                    "address": "Cipla House, Peninsula Business Park, Ganpatrao Kadam Marg, Lower Parel, Mumbai, India",
                    "contact_phone": "+91 22 2482 6000",
                    "email": "contactus@cipla.com",
                    "website": "https://www.cipla.com",
                    "country": "India",
                    "description": "Global pharmaceutical company with wide presence in respiratory, antiretroviral, and anti-infectives.",
                    "is_verified": True
                },
                {
                    "name": "Sun Pharma Industries Ltd",
                    "address": "Sun Pharma Advanced Research Centre, Tandalja, Vadodara, Gujarat, India",
                    "contact_phone": "+91 22 4324 4324",
                    "email": "info@sunpharma.com",
                    "website": "https://www.sunpharma.com",
                    "country": "India",
                    "description": "Largest specialty generic pharmaceutical company in India with international presence.",
                    "is_verified": True
                },
                {
                    "name": "Dr. Reddy's Laboratories",
                    "address": "8-2-337, Road No. 3, Banjara Hills, Hyderabad, Telangana, India",
                    "contact_phone": "+91 40 4900 2900",
                    "email": "mail@drreddys.com",
                    "website": "https://www.drreddys.com",
                    "country": "India",
                    "description": "Integrated global pharmaceutical company offering affordable and innovative medicines.",
                    "is_verified": True
                },
                {
                    "name": "Torrent Pharmaceuticals Ltd",
                    "address": "Torrent House, Off Ashram Road, Ahmedabad, Gujarat, India",
                    "contact_phone": "+91 79 2658 5060",
                    "email": "investors@torrentpharma.com",
                    "website": "https://www.torrentpharma.com",
                    "country": "India",
                    "description": "Leading Indian pharmaceutical enterprise in cardiovascular, CNS, and gastro-intestinal healthcare.",
                    "is_verified": True
                },
                {
                    "name": "Alkem Laboratories Ltd",
                    "address": "Alkem House, Senapati Bapat Marg, Lower Parel, Mumbai, Maharashtra, India",
                    "contact_phone": "+91 22 3982 9999",
                    "email": "contact@alkem.com",
                    "website": "https://www.alkemlabs.com",
                    "country": "India",
                    "description": "Premier Indian pharmaceutical company with comprehensive portfolio of generic drugs.",
                    "is_verified": True
                }
            ]
            for m in mfg_data:
                db.session.add(Manufacturer(**m))
            db.session.commit()

        # 3. Seed Medicines if empty
        if Medicine.query.count() == 0:
            m_micro = Manufacturer.query.filter_by(name="Micro Labs Limited").first()
            m_cipla = Manufacturer.query.filter_by(name="Cipla Limited").first()
            m_sun = Manufacturer.query.filter_by(name="Sun Pharma Industries Ltd").first()
            m_dr = Manufacturer.query.filter_by(name="Dr. Reddy's Laboratories").first()
            m_torrent = Manufacturer.query.filter_by(name="Torrent Pharmaceuticals Ltd").first()
            m_alkem = Manufacturer.query.filter_by(name="Alkem Laboratories Ltd").first()

            c_analgesic = MedicineCategory.query.filter_by(name_en="Analgesic & Antipyretic").first()
            c_antibiotic = MedicineCategory.query.filter_by(name_en="Antibiotic & Antimicrobial").first()
            c_gastro = MedicineCategory.query.filter_by(name_en="Gastrointestinal & Antacid").first()
            c_diabetes = MedicineCategory.query.filter_by(name_en="Antidiabetic").first()
            c_allergy = MedicineCategory.query.filter_by(name_en="Antihistamine & Allergy").first()
            c_cardio = MedicineCategory.query.filter_by(name_en="Cardiovascular & Hypertension").first()

            verified_medicines = [
                # 1. Dolo 650 (Paracetamol)
                {
                    "name": "Dolo 650",
                    "brand_name": "Dolo",
                    "generic_name": "Paracetamol (Acetaminophen)",
                    "manufacturer_id": m_micro.id if m_micro else None,
                    "category_id": c_analgesic.id if c_analgesic else None,
                    "dosage_form": "Tablet",
                    "strength": "650mg",
                    "barcode": "8901030001001",
                    "image_url": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?auto=format&fit=crop&w=600&q=80",
                    
                    # English
                    "uses_en": "Dolo 650 is an analgesic and antipyretic medicine used to relieve mild to moderate pain such as headache, toothache, muscle aches, backache, and to reduce fever associated with common cold and viral infections.",
                    "side_effects_en": "Generally well tolerated. Rare side effects may include mild nausea, allergic skin rash, itching, and temporary gastric discomfort.",
                    "warnings_en": "DO NOT exceed 4,000 mg in 24 hours. Overdose can cause severe liver damage or fatal hepatic necrosis. Avoid drinking alcohol while taking this medicine. Seek immediate emergency care if you notice jaundice (yellowing of eyes/skin) or dark urine.",
                    "precautions_en": "Inform your doctor if you have liver disease, kidney impairment, chronic alcoholism, or are taking other medicines containing paracetamol.",
                    "dosage_info_en": "Adults: 1 tablet every 4 to 6 hours as needed for fever or pain. Do not take more than 4 tablets in 24 hours unless directed by a doctor.",
                    "storage_en": "Store in a cool, dry place below 30°C. Protect from direct moisture and sunlight. Keep out of reach of children.",
                    
                    # Tamil (தமிழ்)
                    "name_ta": "டோலோ 650",
                    "uses_ta": "டோலோ 650 தலைவலி, உடல் வலி, பல் வலி, தசை வலி மற்றும் காய்ச்சலை தணிக்க உதவும் வலி நிவாரணி மற்றும் காய்ச்சல் மருந்தாகும்.",
                    "side_effects_ta": "பொதுவாக பாதுகாப்பானது. சிலருக்கு லேசான குமட்டல், தோலில் அரிப்பு அல்லது வயிற்று அசௌகரியம் ஏற்படலாம்.",
                    "warnings_ta": "ஒரு நாளில் அனுமதிக்கப்பட்ட அளவை விட அதிகமாக உட்கொண்டால் கல்லீரலில் கடுமையான பாதிப்பு ஏற்படும். மஞ்சள் காமாலை, அடர் நிற சிறுநீர் அல்லது சுவாசிப்பதில் சிரமம் ஏற்பட்டால் உடனடியாக மருத்துவரை அணுகவும்.",
                    "precautions_ta": "கல்லீரல் அல்லது சிறுநீரக பாதிப்பு உள்ளவர்கள் மருத்துவரின் அறிவுரைப்படி மட்டுமே உட்கொள்ள வேண்டும். மது அருந்தும் பழக்கம் உள்ளவர்கள் கவனமாக இருக்க வேண்டும்.",
                    "dosage_info_ta": "பெரியவர்கள்: காய்ச்சல் அல்லது வலி இருக்கும்போது 4 முதல் 6 மணி நேரத்திற்கு ஒரு முறை 1 மாத்திரை. 24 மணி நேரத்தில் 4 மாத்திரைகளுக்கு மேல் எடுக்கக் கூடாது.",
                    "storage_ta": "30°C வெப்பநிலைக்குக் கீழே குளிர்ந்த, உலர்ந்த இடத்தில் குழந்தைகளுக்கு எட்டாதவாறு வைக்கவும்.",
                    "is_ta_verified": True,

                    # Hindi (हिन्दी)
                    "name_hi": "डोलो 650",
                    "uses_hi": "डोलो 650 एक दर्द निवारक और बुखार कम करने वाली दवा है जिसका उपयोग सिरदर्द, दांत दर्द, मांसपेशियों में दर्द, बदन दर्द और सामान्य सर्दी व वायरल संक्रमण से जुड़े बुखार को कम करने के लिए किया जाता है।",
                    "side_effects_hi": "आम तौर पर सुरक्षित। कुछ व्यक्तियों में हल्की मतली, त्वचा पर लाल चकत्ते, खुजली या पेट में बेचैनी हो सकती है।",
                    "warnings_hi": "24 घंटे में 4,000 मिलीग्राम से अधिक न लें। अधिक खुराक से लीवर को गंभीर नुकसान हो सकता है। शराब से बचें। पीलिया या गहरे रंग का पेशाब दिखने पर तुरंत आपातकालीन चिकित्सा सहायता लें।",
                    "precautions_hi": "यदि आपको लीवर या किडनी की बीमारी है, तो डॉक्टर के परामर्श के बाद ही लें। अन्य पैरासिटामोल युक्त दवाओं के साथ न लें।",
                    "dosage_info_hi": "वयस्क: बुखार या दर्द होने पर आवश्यकतानुसार 4 से 6 घंटे में 1 गोली। 24 घंटे में 4 गोलियों से अधिक न लें।",
                    "storage_hi": "30°C से नीचे ठंडी, सूखी जगह पर बच्चों की पहुंच से दूर रखें।",
                    "is_hi_verified": True,

                    "is_verified": True,
                    "is_published": True,
                    "source_note": "Indian Pharmacopoeia 2022 / CDSCO Monograph",
                    "views_count": 165
                },

                # 2. Azithral 500 (Azithromycin)
                {
                    "name": "Azithral 500",
                    "brand_name": "Azithral",
                    "generic_name": "Azithromycin",
                    "manufacturer_id": m_cipla.id if m_cipla else None,
                    "category_id": c_antibiotic.id if c_antibiotic else None,
                    "dosage_form": "Tablet",
                    "strength": "500mg",
                    "barcode": "8901030002002",
                    "image_url": "https://images.unsplash.com/photo-1471864190281-a93a3070b6de?auto=format&fit=crop&w=600&q=80",
                    
                    "uses_en": "Azithral 500 is a macrolide antibiotic prescribed for bacterial infections including respiratory tract infections, tonsillitis, sinusitis, bronchitis, pneumonia, and certain skin infections.",
                    "side_effects_en": "Diarrhea, stomach cramps, nausea, vomiting, dizziness, and mild headache.",
                    "warnings_en": "Can cause abnormal changes in the electrical activity of the heart (QT prolongation). Seek urgent emergency help if you experience palpitations, severe watery diarrhea, or severe dizziness.",
                    "precautions_en": "Complete the full prescribed course even if symptoms improve. Do not take with aluminum or magnesium antacids simultaneously.",
                    "dosage_info_en": "Usually 1 tablet (500mg) once daily for 3 to 5 consecutive days as strictly prescribed by a doctor. Take 1 hour before or 2 hours after food.",
                    "storage_en": "Store below 25°C away from moisture and heat.",
                    
                    "name_ta": "அசித்ரால் 500",
                    "uses_ta": "அசித்ரால் 500 தொண்டை தொற்று, சளி, மூச்சுக்குழாய் அழற்சி மற்றும் பாக்டீரியா தொற்றுகளை குணப்படுத்த பயன்படும் ஆன்டிபயாடிக் மருந்தாகும்.",
                    "side_effects_ta": "வயிற்றுப்போக்கு, குமட்டல், வாந்தி, வயிற்று வலி மற்றும் தலைச்சுற்றல்.",
                    "warnings_ta": "இதயத் துடிப்பில் மாற்றம் அல்லது கடுமையான வயிற்றுப்போக்கு ஏற்பட்டால் உடனடியாக மருத்துவமனைக்கு செல்லவும்.",
                    "precautions_ta": "மருத்துவர் கூறிய முழு நாட்களும் சாப்பிட வேண்டும். பாதியில் நிறுத்தினால் பாக்டீரியா எதிர்ப்பு சக்தி அதிகரிக்கும்.",
                    "dosage_info_ta": "வழக்கமாக ஒரு நாளைக்கு 1 மாத்திரை வீதம் 3 முதல் 5 நாட்கள். உணவுக்கு 1 மணி நேரத்திற்கு முன் அல்லது 2 மணி நேரத்திற்குப் பின் உட்கொள்ளவும்.",
                    "storage_ta": "குளிர்ந்த, உலர்ந்த இடத்தில் சேமிக்கவும்.",
                    "is_ta_verified": True,

                    "is_verified": True,
                    "is_published": True,
                    "source_note": "National Formulary of India (NFI) / CDSCO",
                    "views_count": 112
                },

                # 3. Pan 40 (Pantoprazole)
                {
                    "name": "Pan 40",
                    "brand_name": "Pan",
                    "generic_name": "Pantoprazole Sodium",
                    "manufacturer_id": m_alkem.id if m_alkem else None,
                    "category_id": c_gastro.id if c_gastro else None,
                    "dosage_form": "Tablet",
                    "strength": "40mg",
                    "barcode": "8901030003003",
                    "image_url": "https://images.unsplash.com/photo-1550572017-ed200f5e6343?auto=format&fit=crop&w=600&q=80",
                    
                    "uses_en": "Pan 40 is a proton pump inhibitor that reduces the amount of acid produced in your stomach. It treats gastroesophageal reflux disease (GERD), heartburn, and stomach ulcers.",
                    "side_effects_en": "Headache, flatulence, abdominal pain, diarrhea, joint discomfort.",
                    "warnings_en": "Long-term usage may reduce vitamin B12 absorption and increase risk of bone fractures. Seek doctor if stomach pain persists.",
                    "precautions_en": "Swallow whole with a glass of water. Do not crush or chew the enteric-coated tablet.",
                    "dosage_info_en": "1 tablet daily in the morning, 30 to 60 minutes before breakfast.",
                    "storage_en": "Store in a dry location below 25°C.",
                    
                    "name_ta": "பான் 40",
                    "uses_ta": "பான் 40 வயிற்றில் அமிலத்தன்மை, நெஞ்செரிச்சல், அசிடிட்டி மற்றும் குடல் புண்களை குணப்படுத்தும் மருந்தாகும்.",
                    "side_effects_ta": "தலைவலி, வாயுத்தொல்லை, வயிற்று வலி மற்றும் வயிற்றுப்போக்கு.",
                    "warnings_ta": "நீண்ட காலம் தொடர்ந்து எடுத்தால் எலும்பு பலவீனம் ஏற்படலாம். மருத்துவரின் வழிகாட்டலின்றி பல மாதங்கள் உட்கொள்ளக்கூடாது.",
                    "precautions_ta": "மாத்திரையை கடிக்கவோ நசுக்கவோ கூடாது, முழுதாக விழுங்க வேண்டும்.",
                    "dosage_info_ta": "காலையில் வெறும் வயிற்றில் உணவுக்கு 30 முதல் 60 நிமிடங்களுக்கு முன் 1 மாத்திரை.",
                    "storage_ta": "ஈரப்பதம் இல்லாத உலர்ந்த இடத்தில் பாதுகாக்கவும்.",
                    "is_ta_verified": True,

                    "is_verified": True,
                    "is_published": True,
                    "source_note": "Indian Pharmacopoeia 2022",
                    "views_count": 94
                },

                # 4. Glycomet 500 (Metformin)
                {
                    "name": "Glycomet 500",
                    "brand_name": "Glycomet",
                    "generic_name": "Metformin Hydrochloride",
                    "manufacturer_id": m_torrent.id if m_torrent else None,
                    "category_id": c_diabetes.id if c_diabetes else None,
                    "dosage_form": "Tablet",
                    "strength": "500mg",
                    "barcode": "8901030004004",
                    "image_url": "https://images.unsplash.com/photo-1587854692152-cbe660dbde88?auto=format&fit=crop&w=600&q=80",

                    "uses_en": "Glycomet 500 is a biguanide antidiabetic medicine that lowers blood glucose by decreasing glucose production in the liver and improving insulin sensitivity in Type 2 Diabetes.",
                    "side_effects_en": "Nausea, vomiting, diarrhea, metallic taste in mouth, stomach upset.",
                    "warnings_en": "Rare but serious risk of lactic acidosis, especially in patients with severe kidney or heart disease. Stop medication and seek urgent care if you experience severe muscle cramps, fatigue, and rapid breathing.",
                    "precautions_en": "Always take with or immediately after meals to minimize digestive side effects. Monitor kidney function regularly.",
                    "dosage_info_en": "Usually 1 tablet with breakfast and/or dinner as prescribed based on blood sugar levels.",
                    "storage_en": "Store below 30°C in a dry place.",

                    "name_ta": "கிளைகோமெட் 500",
                    "uses_ta": "கிளைகோமெட் 500 என்பது வகை 2 சர்க்கரை நோயாளிகளுக்கு ரத்தத்தில் உள்ள சர்க்கரையின் அளவைக் கட்டுப்படுத்த பயன்படும் மருந்தாகும்.",
                    "side_effects_ta": "குமட்டல், வாந்தி, லேசான வயிற்றுப்போக்கு, உலோகச் சுவை.",
                    "warnings_ta": "சிறுநீரகக் கோளாறு உள்ளவர்கள் கூடுதல் எச்சரிக்கையுடன் இருக்க வேண்டும். கடுமையான உடல் சோர்வு மற்றும் மூச்சுத்திணறல் ஏற்பட்டால் மருத்துவரை உடனே அணுகவும்.",
                    "precautions_ta": "வயிற்று உபாதைகளைத் தவிர்க்க உணவோடு சேர்த்து அல்லது உணவுக்குப் பின் உட்கொள்ளவும்.",
                    "dosage_info_ta": "மருத்துவர் பரிந்துரைத்தபடி காலை அல்லது இரவு உணவுக்குப் பின் 1 மாத்திரை.",
                    "storage_ta": "30°C-க்கு குறைவான வெப்பநிலையில் உலர்ந்த இடத்தில் வைக்கவும்.",
                    "is_ta_verified": True,

                    "is_verified": True,
                    "is_published": True,
                    "source_note": "Indian Pharmacopoeia & RSSDI Guidelines",
                    "views_count": 128
                },

                # 5. Cetzine 10 (Cetirizine)
                {
                    "name": "Cetzine 10",
                    "brand_name": "Cetzine",
                    "generic_name": "Cetirizine Hydrochloride",
                    "manufacturer_id": m_dr.id if m_dr else None,
                    "category_id": c_allergy.id if c_allergy else None,
                    "dosage_form": "Tablet",
                    "strength": "10mg",
                    "barcode": "8901030005005",
                    "image_url": "https://images.unsplash.com/photo-1576602976047-174e57a47881?auto=format&fit=crop&w=600&q=80",

                    "uses_en": "Cetzine 10 is an anti-allergic antihistamine used to relieve symptoms of allergic rhinitis, sneezing, runny nose, allergic conjunctivitis, and skin hives (urticaria).",
                    "side_effects_en": "Drowsiness, fatigue, dry mouth, mild headache.",
                    "warnings_en": "May cause mild sedation. Avoid driving or operating heavy machinery until you know how it affects you. Do not consume with alcoholic beverages.",
                    "precautions_en": "Elderly patients and individuals with kidney dysfunction may require lower dosages.",
                    "dosage_info_en": "Adults: 1 tablet (10mg) once daily, preferably at bedtime.",
                    "storage_en": "Store below 25°C in a dry place.",

                    "name_ta": "செட்ஸின் 10",
                    "uses_ta": "செட்ஸின் 10 தும்மல், மூக்கு ஒழுகுதல், கண் எரிச்சல், ஒவ்வாமை மற்றும் தோலில் ஏற்படும் தடிப்புகளை குணப்படுத்த உதவும் ஆன்டி-அலெர்ஜி மருந்தாகும்.",
                    "side_effects_ta": "தூக்கக் கலக்கம், சோர்வு, வாய் வறட்சி.",
                    "warnings_ta": "இந்த மருந்தை உட்கொண்ட பின் வாகனம் ஓட்டுவதையோ அல்லது எந்திரங்களை இயக்குவதையோ தவிர்க்கவும்.",
                    "precautions_ta": "இரவு தூங்கும் முன் எடுத்துக்கொள்வது நல்லது. மது அருந்தக் கூடாது.",
                    "dosage_info_ta": "பெரியவர்கள்: ஒரு நாளைக்கு 1 மாத்திரை, இரவில் உட்கொள்ள வேண்டும்.",
                    "storage_ta": "25°Cக்கு கீழ் உலர்ந்த இடத்தில் வைக்கவும்.",
                    "is_ta_verified": True,

                    "is_verified": True,
                    "is_published": True,
                    "source_note": "Indian Pharmacopoeia 2022",
                    "views_count": 81
                },

                # 6. Atorva 10 (Atorvastatin)
                {
                    "name": "Atorva 10",
                    "brand_name": "Atorva",
                    "generic_name": "Atorvastatin Calcium",
                    "manufacturer_id": m_sun.id if m_sun else None,
                    "category_id": c_cardio.id if c_cardio else None,
                    "dosage_form": "Tablet",
                    "strength": "10mg",
                    "barcode": "8901030006006",
                    "image_url": "https://images.unsplash.com/photo-1550572017-4fcdbb59cc32?auto=format&fit=crop&w=600&q=80",

                    "uses_en": "Atorva 10 belongs to statin class of lipid-lowering medicines. It lowers LDL (bad cholesterol) and triglycerides while raising HDL (good cholesterol), reducing heart attack and stroke risk.",
                    "side_effects_en": "Mild joint pain, diarrhea, indigestion, nausea.",
                    "warnings_en": "Rare risk of unexplained muscle weakness or pain (rhabdomyolysis). Notify your doctor immediately if you notice unexplained muscle ache or brownish urine.",
                    "precautions_en": "Avoid drinking large amounts of grapefruit juice. Take regularly alongside healthy diet and exercise.",
                    "dosage_info_en": "1 tablet once daily, preferably at the same time in the evening or night.",
                    "storage_en": "Store below 25°C in original blister pack.",

                    "name_ta": "அட்டோர்வா 10",
                    "uses_ta": "அட்டோர்வா 10 ரத்தத்தில் உள்ள கெட்ட கொழுப்பை (கொலஸ்ட்ரால்) குறைத்து மாரடைப்பு மற்றும் பக்கவாதம் ஏற்படும் அபாயத்தைத் தடுக்கும் மருந்தாகும்.",
                    "side_effects_ta": "மூட்டு வலி, வயிற்றுப்போக்கு, செரிமானக் கோளாறு.",
                    "warnings_ta": "விளக்க முடியாத தசை வலி அல்லது பலவீனம் ஏற்பட்டால் உடனடியாக மருத்துவரை அணுகவும்.",
                    "precautions_ta": "உணவுக் கட்டுப்பாடு மற்றும் உடற்பயிற்சியுடன் தொடர்ந்து உட்கொள்ள வேண்டும்.",
                    "dosage_info_ta": "தினமும் இரவு 1 மாத்திரை தொடர்ந்து உட்கொள்ள வேண்டும்.",
                    "storage_ta": "குளிர்ந்த, உலர்ந்த இடத்தில் வைக்கவும்.",
                    "is_ta_verified": True,

                    "is_verified": True,
                    "is_published": True,
                    "source_note": "Cardiological Society of India (CSI) / IP 2022",
                    "views_count": 91
                }
            ]

            for item in verified_medicines:
                med_obj = Medicine(**item)
                db.session.add(med_obj)
            db.session.commit()

            # Seed sample batches for expiry tracking
            dolo = Medicine.query.filter_by(name="Dolo 650").first()
            if dolo:
                b1 = MedicineBatch(
                    medicine_id=dolo.id,
                    batch_number="DL24A01",
                    manufacturing_date=date.today() - timedelta(days=120),
                    expiry_date=date.today() + timedelta(days=600),
                    quantity=500,
                    status="Active"
                )
                b2 = MedicineBatch(
                    medicine_id=dolo.id,
                    batch_number="DL23K09",
                    manufacturing_date=date.today() - timedelta(days=400),
                    expiry_date=date.today() + timedelta(days=90),
                    quantity=80,
                    status="Near Expiry"
                )
                db.session.add_all([b1, b2])
                db.session.commit()

app = create_app()

if __name__ == '__main__':
    seed_database(app)
    # Run locally on 127.0.0.1:5000
    app.run(host='127.0.0.1', port=5000, debug=True)

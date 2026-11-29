from datetime import datetime
from extensions import db

class Manufacturer(db.Model):
    __tablename__ = 'manufacturers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), unique=True, nullable=False, index=True)
    address = db.Column(db.Text, nullable=True)
    contact_phone = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    website = db.Column(db.String(255), nullable=True)
    country = db.Column(db.String(80), default='India')
    description = db.Column(db.Text, nullable=True)
    is_verified = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    medicines = db.relationship('Medicine', backref='manufacturer', lazy='dynamic')

    def __repr__(self):
        return f'<Manufacturer {self.name}>'

class MedicineCategory(db.Model):
    __tablename__ = 'medicine_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name_en = db.Column(db.String(100), unique=True, nullable=False)
    name_ta = db.Column(db.String(150), nullable=True)
    name_hi = db.Column(db.String(150), nullable=True)
    icon = db.Column(db.String(60), default='bi-capsule')
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    medicines = db.relationship('Medicine', backref='category', lazy='dynamic')

    def get_name(self, lang='en'):
        if lang == 'ta' and self.name_ta:
            return self.name_ta
        if lang == 'hi' and self.name_hi:
            return self.name_hi
        return self.name_en

    def __repr__(self):
        return f'<Category {self.name_en}>'

class Medicine(db.Model):
    __tablename__ = 'medicines'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    brand_name = db.Column(db.String(200), nullable=False, index=True)
    generic_name = db.Column(db.String(250), nullable=False, index=True)
    manufacturer_id = db.Column(db.Integer, db.ForeignKey('manufacturers.id', ondelete='SET NULL'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('medicine_categories.id', ondelete='SET NULL'), nullable=True)
    dosage_form = db.Column(db.String(80), default='Tablet')
    strength = db.Column(db.String(80), default='')
    barcode = db.Column(db.String(64), nullable=True, index=True)
    image_url = db.Column(db.String(500), nullable=True)
    
    # English Clinical Information
    uses_en = db.Column(db.Text, nullable=False)
    side_effects_en = db.Column(db.Text, nullable=False)
    warnings_en = db.Column(db.Text, nullable=False)
    precautions_en = db.Column(db.Text, nullable=True)
    dosage_info_en = db.Column(db.Text, nullable=True)
    storage_en = db.Column(db.Text, nullable=False)
    
    # Tamil Clinical Information (தமிழ்)
    name_ta = db.Column(db.String(200), nullable=True)
    uses_ta = db.Column(db.Text, nullable=True)
    side_effects_ta = db.Column(db.Text, nullable=True)
    warnings_ta = db.Column(db.Text, nullable=True)
    precautions_ta = db.Column(db.Text, nullable=True)
    dosage_info_ta = db.Column(db.Text, nullable=True)
    storage_ta = db.Column(db.Text, nullable=True)
    is_ta_verified = db.Column(db.Boolean, default=False)
    
    # Hindi Clinical Information (हिन्दी)
    name_hi = db.Column(db.String(200), nullable=True)
    uses_hi = db.Column(db.Text, nullable=True)
    side_effects_hi = db.Column(db.Text, nullable=True)
    warnings_hi = db.Column(db.Text, nullable=True)
    precautions_hi = db.Column(db.Text, nullable=True)
    dosage_info_hi = db.Column(db.Text, nullable=True)
    storage_hi = db.Column(db.Text, nullable=True)
    is_hi_verified = db.Column(db.Boolean, default=False)
    
    # Publishing & Verification
    is_verified = db.Column(db.Boolean, default=True)
    is_published = db.Column(db.Boolean, default=True)
    source_note = db.Column(db.String(255), default='Indian Pharmacopoeia & Drug Formulary')
    source_name = db.Column(db.String(150), default='Indian Pharmacopoeia & Drug Formulary')
    source_url = db.Column(db.String(500), nullable=True)
    retrieval_date = db.Column(db.DateTime, nullable=True)
    verification_status = db.Column(db.String(80), default='Verified')
    is_online_fetched = db.Column(db.Boolean, default=False)
    views_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Batches (Optional expiry tracking)
    batches = db.relationship('MedicineBatch', backref='medicine', lazy='dynamic', cascade='all, delete-orphan')

    # Localization accessors
    def get_localized_name(self, lang='en'):
        if lang == 'ta' and self.name_ta:
            return self.name_ta
        if lang == 'hi' and self.name_hi:
            return self.name_hi
        return self.name

    def get_localized_field(self, field_name, lang='en'):
        """Return (text, is_verified, is_fallback)"""
        if lang in ['ta', 'hi']:
            val = getattr(self, f"{field_name}_{lang}", None)
            is_verified = getattr(self, f"is_{lang}_verified", False)
            if val and val.strip():
                return val, is_verified, False
            # Fallback to verified English
            return getattr(self, f"{field_name}_en", ""), False, True
        else:
            return getattr(self, f"{field_name}_en", ""), True, False

    def is_translation_verified(self, lang='en'):
        if lang in ['ta', 'hi']:
            return getattr(self, f"is_{lang}_verified", False)
        return True

    def __repr__(self):
        return f'<Medicine {self.name}>'

class MedicineBatch(db.Model):
    __tablename__ = 'medicine_batches'
    
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id', ondelete='CASCADE'), nullable=False)
    batch_number = db.Column(db.String(60), nullable=False, index=True)
    manufacturing_date = db.Column(db.Date, nullable=False)
    expiry_date = db.Column(db.Date, nullable=False, index=True)
    quantity = db.Column(db.Integer, default=0)
    status = db.Column(db.String(30), default='Active') # Active, Near Expiry, Expired
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SearchHistory(db.Model):
    __tablename__ = 'search_history'
    
    id = db.Column(db.Integer, primary_key=True)
    query_text = db.Column('query', db.String(200), nullable=False, index=True)
    search_type = db.Column(db.String(50), default='text')
    results_count = db.Column(db.Integer, default=0)
    ip_address = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

class ScanHistory(db.Model):
    __tablename__ = 'scan_history'
    
    id = db.Column(db.Integer, primary_key=True)
    scan_type = db.Column(db.String(30), nullable=False, index=True) # photo or barcode
    scanned_value = db.Column(db.String(255), nullable=True)
    detected_text = db.Column(db.Text, nullable=True)
    matched_medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id', ondelete='SET NULL'), nullable=True)
    image_path = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(40), default='success') # success, not_found, unclear
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    matched_medicine = db.relationship('Medicine', backref='scans')

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(40), default='info')
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class OnlineSearchCache(db.Model):
    __tablename__ = 'online_search_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    query_key = db.Column(db.String(200), nullable=False, index=True)
    result_json = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default='found') # found, not_found, error
    source_name = db.Column(db.String(150), nullable=True)
    source_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)

    def is_expired(self):
        return datetime.utcnow() > self.expires_at

    def __repr__(self):
        return f'<OnlineSearchCache {self.query_key} ({self.status})>'

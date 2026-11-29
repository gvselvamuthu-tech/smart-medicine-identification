from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify
from models import Medicine, MedicineCategory, SearchHistory, Manufacturer
from extensions import db
from services.language_service import get_current_language, t

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    lang = get_current_language()
    
    # 1. Popular medicines (top views)
    popular_medicines = Medicine.query.filter_by(is_published=True).order_by(Medicine.views_count.desc(), Medicine.name.asc()).limit(8).all()
    
    # 2. Recently searched queries (anonymous / global recent)
    recent_searches = SearchHistory.query.order_by(SearchHistory.created_at.desc()).limit(8).all()
    recent_query_terms = list(dict.fromkeys([s.query_text for s in recent_searches if s.query_text]))[:6]

    # 3. Categories with medicines
    categories = MedicineCategory.query.order_by(MedicineCategory.name_en.asc()).all()

    # 4. Atlas sample items
    atlas_samples = Medicine.query.filter_by(is_published=True).order_by(Medicine.name.asc()).limit(6).all()

    return render_template(
        'home.html',
        popular_medicines=popular_medicines,
        recent_queries=recent_query_terms,
        categories=categories,
        atlas_samples=atlas_samples,
        current_lang=lang
    )

@main_bp.route('/set-language/<lang>')
def set_language(lang):
    if lang in ['en', 'ta', 'hi']:
        session['lang'] = lang
    referer = request.headers.get('Referer')
    return redirect(referer or url_for('main.home'))

@main_bp.route('/set-font-size/<size>')
def set_font_size(size):
    if size in ['small', 'normal', 'large']:
        session['font_size'] = size
    referer = request.headers.get('Referer')
    return redirect(referer or url_for('main.home'))

@main_bp.route('/api/autocomplete')
def autocomplete():
    query = request.args.get('q', '').strip()
    if len(query) < 2:
        return jsonify([])

    lang = get_current_language()
    like_term = f"%{query}%"

    medicines = Medicine.query.filter(
        Medicine.is_published == True,
        (
            Medicine.name.ilike(like_term) |
            Medicine.brand_name.ilike(like_term) |
            Medicine.generic_name.ilike(like_term) |
            Medicine.name_ta.ilike(like_term) |
            Medicine.name_hi.ilike(like_term)
        )
    ).limit(10).all()

    results = []
    for med in medicines:
        name_display = med.get_localized_name(lang)
        results.append({
            "id": med.id,
            "name": name_display,
            "brand": med.brand_name,
            "generic": med.generic_name,
            "strength": med.strength,
            "dosage_form": med.dosage_form,
            "image_url": med.image_url,
            "url": url_for('medicine.details', medicine_id=med.id)
        })

    return jsonify(results)

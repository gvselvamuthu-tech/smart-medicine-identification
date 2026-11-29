import difflib
from flask import Blueprint, render_template, request, session, abort, redirect, url_for
from models import Medicine, MedicineCategory, Manufacturer, SearchHistory, MedicineBatch
from extensions import db
from services.language_service import get_current_language, t
from services.online_medicine_service import search_with_online_fallback

medicine_bp = Blueprint('medicine', __name__, url_prefix='/medicine')

@medicine_bp.route('/search')
def search():
    query = request.args.get('q', '').strip()
    category_id = request.args.get('category', type=int)
    manufacturer_id = request.args.get('manufacturer', type=int)
    page = request.args.get('page', 1, type=int)
    lang = get_current_language()

    base_query = Medicine.query.filter_by(is_published=True)

    if category_id:
        base_query = base_query.filter_by(category_id=category_id)
    if manufacturer_id:
        base_query = base_query.filter_by(manufacturer_id=manufacturer_id)

    matched_medicines = []
    did_fuzzy = False
    from_online = False
    online_source = None
    online_source_url = None
    online_failed = False

    if query:
        like_term = f"%{query}%"
        # 1. Search local database first
        results = base_query.outerjoin(Manufacturer).filter(
            (Medicine.name.ilike(like_term)) |
            (Medicine.brand_name.ilike(like_term)) |
            (Medicine.generic_name.ilike(like_term)) |
            (Medicine.barcode == query) |
            (Medicine.name_ta.ilike(like_term)) |
            (Medicine.name_hi.ilike(like_term)) |
            (Manufacturer.name.ilike(like_term))
        ).all()

        if results:
            matched_medicines = results
        else:
            # 2. If no matching local record exists, retrieve from configured online sources
            online_res = search_with_online_fallback(query, category_id=category_id, manufacturer_id=manufacturer_id)
            if online_res.get('online_retrieved') and online_res.get('results'):
                matched_medicines = online_res['results']
                from_online = True
                online_source = online_res.get('source')
                online_source_url = online_res.get('source_url')
            else:
                # 3. Fallback: Check phonetic / typo tolerance against local database
                all_published = base_query.all()
                scored = []
                q_lower = query.lower()

                for med in all_published:
                    name_ratio = difflib.SequenceMatcher(None, q_lower, med.name.lower()).ratio()
                    brand_ratio = difflib.SequenceMatcher(None, q_lower, med.brand_name.lower()).ratio()
                    generic_ratio = difflib.SequenceMatcher(None, q_lower, med.generic_name.lower()).ratio()
                    best_r = max(name_ratio, brand_ratio, generic_ratio)
                    
                    if best_r >= 0.55: # Typo threshold
                        scored.append((best_r, med))

                scored.sort(key=lambda x: x[0], reverse=True)
                fuzzy_results = [m for _, m in scored]
                if fuzzy_results:
                    matched_medicines = fuzzy_results
                    did_fuzzy = True
                else:
                    online_failed = True

        # Log search query anonymously
        try:
            ip = request.remote_addr
            history = SearchHistory(
                query_text=query,
                search_type='text',
                results_count=len(matched_medicines),
                ip_address=ip
            )
            db.session.add(history)
            db.session.commit()
        except Exception:
            db.session.rollback()

    else:
        # If no query but filters applied
        matched_medicines = base_query.order_by(Medicine.name.asc()).all()

    # Pagination for results
    per_page = 12
    total = len(matched_medicines)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_items = matched_medicines[start:end]
    total_pages = (total + per_page - 1) // per_page or 1

    categories = MedicineCategory.query.order_by(MedicineCategory.name_en.asc()).all()
    manufacturers = Manufacturer.query.order_by(Manufacturer.name.asc()).all()

    return render_template(
        'medicine_search.html',
        medicines=paginated_items,
        query=query,
        selected_category=category_id,
        selected_manufacturer=manufacturer_id,
        categories=categories,
        manufacturers=manufacturers,
        current_page=page,
        total_pages=total_pages,
        total_count=total,
        did_fuzzy=did_fuzzy,
        from_online=from_online,
        online_source=online_source,
        online_source_url=online_source_url,
        online_failed=online_failed,
        current_lang=lang
    )

@medicine_bp.route('/<int:medicine_id>')
def details(medicine_id):
    med = Medicine.query.get_or_404(medicine_id)
    lang = get_current_language()

    # Increment view count
    try:
        med.views_count = (med.views_count or 0) + 1
        db.session.commit()
    except Exception:
        db.session.rollback()

    # Retrieve localized content
    name_display = med.get_localized_name(lang)
    uses, uses_ver, uses_fallback = med.get_localized_field('uses', lang)
    side_effects, se_ver, se_fallback = med.get_localized_field('side_effects', lang)
    warnings, warn_ver, warn_fallback = med.get_localized_field('warnings', lang)
    precautions, prec_ver, prec_fallback = med.get_localized_field('precautions', lang)
    dosage, dose_ver, dose_fallback = med.get_localized_field('dosage_info', lang)
    storage, stor_ver, stor_fallback = med.get_localized_field('storage', lang)

    # Plain language summary (first sentence of uses)
    summary_plain = uses.split('.')[0] if uses else "Essential medicinal product."

    # Active batches if any
    batches = MedicineBatch.query.filter_by(medicine_id=med.id).order_by(MedicineBatch.expiry_date.asc()).all()

    # Related medicines in the same category
    related_medicines = Medicine.query.filter(
        Medicine.category_id == med.category_id,
        Medicine.id != med.id,
        Medicine.is_published == True
    ).limit(4).all()

    return render_template(
        'medicine_details.html',
        medicine=med,
        name_display=name_display,
        summary_plain=summary_plain,
        uses=uses,
        uses_fallback=uses_fallback,
        side_effects=side_effects,
        warnings=warnings,
        precautions=precautions,
        dosage=dosage,
        storage=storage,
        is_verified_lang=med.is_translation_verified(lang),
        batches=batches,
        related_medicines=related_medicines,
        current_lang=lang
    )

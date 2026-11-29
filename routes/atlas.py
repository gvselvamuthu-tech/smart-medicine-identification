import string
from flask import Blueprint, render_template, request
from models import Medicine, MedicineCategory, Manufacturer
from services.language_service import get_current_language, t

atlas_bp = Blueprint('atlas', __name__, url_prefix='/atlas')

@atlas_bp.route('/')
def directory():
    letter = request.args.get('letter', '').strip().upper()
    category_id = request.args.get('category', type=int)
    manufacturer_id = request.args.get('manufacturer', type=int)
    search_q = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    lang = get_current_language()

    query = Medicine.query.filter_by(is_published=True)

    if letter and letter in string.ascii_uppercase:
        query = query.filter(Medicine.name.startswith(letter))
    
    if category_id:
        query = query.filter(Medicine.category_id == category_id)

    if manufacturer_id:
        query = query.filter(Medicine.manufacturer_id == manufacturer_id)

    if search_q:
        like_term = f"%{search_q}%"
        query = query.filter(
            Medicine.name.ilike(like_term) |
            Medicine.brand_name.ilike(like_term) |
            Medicine.generic_name.ilike(like_term)
        )

    # Order alphabetically
    query = query.order_by(Medicine.name.asc())

    per_page = 16
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    categories = MedicineCategory.query.order_by(MedicineCategory.name_en.asc()).all()
    manufacturers = Manufacturer.query.order_by(Manufacturer.name.asc()).all()
    letters = list(string.ascii_uppercase)

    # Compute letter frequency count for quick user reference
    letter_counts = {}
    for l in letters:
        c = Medicine.query.filter(Medicine.is_published == True, Medicine.name.startswith(l)).count()
        letter_counts[l] = c

    return render_template(
        'medicine_atlas.html',
        medicines=pagination.items,
        pagination=pagination,
        current_letter=letter,
        letters=letters,
        letter_counts=letter_counts,
        selected_category=category_id,
        selected_manufacturer=manufacturer_id,
        search_q=search_q,
        categories=categories,
        manufacturers=manufacturers,
        current_lang=lang
    )

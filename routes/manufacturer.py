from flask import Blueprint, render_template, request
from models import Manufacturer, Medicine
from services.language_service import get_current_language

manufacturer_bp = Blueprint('manufacturer', __name__, url_prefix='/manufacturers')

@manufacturer_bp.route('/')
def list_all():
    search = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    lang = get_current_language()

    query = Manufacturer.query.filter_by(is_verified=True)
    if search:
        query = query.filter(Manufacturer.name.ilike(f"%{search}%"))

    query = query.order_by(Manufacturer.name.asc())
    pagination = query.paginate(page=page, per_page=12, error_out=False)

    return render_template(
        'manufacturers.html',
        manufacturers=pagination.items,
        pagination=pagination,
        search=search,
        current_lang=lang
    )

@manufacturer_bp.route('/<int:manufacturer_id>')
def details(manufacturer_id):
    mfg = Manufacturer.query.get_or_404(manufacturer_id)
    lang = get_current_language()

    # List of medicines by this manufacturer
    medicines = Medicine.query.filter_by(manufacturer_id=mfg.id, is_published=True).order_by(Medicine.name.asc()).all()

    return render_template(
        'manufacturer_details.html',
        manufacturer=mfg,
        medicines=medicines,
        current_lang=lang
    )

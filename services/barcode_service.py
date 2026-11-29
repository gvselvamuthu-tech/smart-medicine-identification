import re
from models import Medicine, ScanHistory
from extensions import db

def normalize_barcode(barcode: str) -> str:
    """Clean barcode string by stripping non-alphanumeric characters."""
    if not barcode:
        return ""
    return re.sub(r'[^a-zA-Z0-9]', '', barcode.strip())

def lookup_medicine_by_barcode(barcode_raw: str, user_id=None, log_scan=True) -> dict:
    """Lookup medicine by barcode with graceful error handling and exact prompt notification."""
    code = normalize_barcode(barcode_raw)
    if not code:
        return {
            "found": False,
            "medicine": None,
            "message": "Medicine details not found. Please verify the barcode or search by medicine name."
        }
    
    # 1. Exact match on barcode
    med = Medicine.query.filter_by(barcode=code, is_published=True).first()
    
    # 2. Match without leading zeros if 13-digit EAN vs 12-digit UPC
    if not med and len(code) == 13 and code.startswith('0'):
        med = Medicine.query.filter_by(barcode=code[1:], is_published=True).first()
    elif not med and len(code) == 12:
        med = Medicine.query.filter_by(barcode='0' + code, is_published=True).first()

    status = 'success' if med else 'not_found'

    if log_scan:
        try:
            scan_log = ScanHistory(
                scan_type='barcode',
                scanned_value=barcode_raw,
                matched_medicine_id=med.id if med else None,
                status=status
            )
            db.session.add(scan_log)
            db.session.commit()
        except Exception:
            db.session.rollback()

    if med:
        return {
            "found": True,
            "medicine": med,
            "message": f"Found medicine: {med.name}"
        }
    else:
        return {
            "found": False,
            "medicine": None,
            "message": "Medicine details not found. Please verify the barcode or search by medicine name."
        }

import json
from pathlib import Path
from flask import session, request

BASE_DIR = Path(__file__).resolve().parent.parent
TRANSLATIONS_DIR = BASE_DIR / 'translations'

_translations = {}

SUPPORTED_LANGUAGES = ['en', 'ta', 'hi']

def load_translations():
    global _translations
    for lang in SUPPORTED_LANGUAGES:
        file_path = TRANSLATIONS_DIR / f"{lang}.json"
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                _translations[lang] = json.load(f)
        else:
            _translations[lang] = {}

# Initial load
load_translations()

def get_current_language():
    # 1. Query parameter override ?lang=...
    requested_lang = request.args.get('lang')
    if requested_lang in SUPPORTED_LANGUAGES:
        session['lang'] = requested_lang
        return requested_lang
    
    # 2. Session value
    if 'lang' in session and session['lang'] in SUPPORTED_LANGUAGES:
        return session['lang']
    
    # 3. Fallback default English
    session['lang'] = 'en'
    return 'en'

def t(key, lang=None, default=None):
    if not _translations:
        load_translations()
    if not lang:
        lang = get_current_language()
    
    text = _translations.get(lang, {}).get(key)
    if text:
        return text
    # Fallback to English
    text_en = _translations.get('en', {}).get(key)
    if text_en:
        return text_en
    return default if default is not None else key

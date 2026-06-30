import phonenumbers
from dateutil import parser
import re

def normalize_phone(phone_str: str, default_region: str = "US") -> str:
    """Parses a phone string and returns E.164 format. Returns None if invalid."""
    if not phone_str:
        return None
    try:
        parsed = phonenumbers.parse(phone_str, default_region)
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except phonenumbers.phonenumberutil.NumberParseException:
        pass
    return None

def normalize_date(date_str: str) -> str:
    """Parses a date string and returns YYYY-MM format. Returns None if invalid."""
    if not date_str:
        return None
    try:
        # fuzzy=True helps ignore surrounding text like "Summer" or "approx"
        parsed_date = parser.parse(date_str, fuzzy=True)
        return parsed_date.strftime("%Y-%m")
    except (ValueError, OverflowError):
        return None

def canonicalize_skill(skill_str: str) -> str:
    """Converts skill to lowercase, strips whitespace, and removes special chars."""
    if not skill_str:
        return None
    # Remove anything that isn't alphanumeric, +, # (for C++, C#), or space
    clean_str = re.sub(r'[^a-zA-Z0-9\+\#\s]', '', skill_str)
    return clean_str.strip().lower()

def normalize_country(country_str: str) -> str:
    """
    Normalizes to ISO-3166 alpha-2. 
    (Kept simple for this exercise with a basic mapping dictionary)
    """
    if not country_str:
        return None
    
    mapping = {
        "united states": "US", "usa": "US", "us": "US",
        "united kingdom": "GB", "uk": "GB",
        "india": "IN", "ind": "IN",
        "canada": "CA", "can": "CA"
    }
    
    normalized = country_str.strip().lower()
    return mapping.get(normalized, country_str.strip()[:2].upper()) # Fallback to first two letters if unknown
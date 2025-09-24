"""
Utility functions for data validation and sanitization
"""

import re
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

logger = logging.getLogger(__name__)

def validate_email(email: str) -> bool:
    """Validate email address format"""
    if not email or not isinstance(email, str):
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))

def validate_phone(phone: str) -> bool:
    """Validate phone number format"""
    if not phone or not isinstance(phone, str):
        return False
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check if it has 10-15 digits (international format)
    return 10 <= len(digits_only) <= 15

def validate_url(url: str) -> bool:
    """Validate URL format"""
    if not url or not isinstance(url, str):
        return False
    
    pattern = r'^https?://(?:[-\w.])+(?:\:[0-9]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?$'
    return bool(re.match(pattern, url.strip()))

def sanitize_text(text: str, max_length: int = 1000) -> str:
    """Sanitize text input"""
    if not text or not isinstance(text, str):
        return ""
    
    # Remove control characters and normalize whitespace
    sanitized = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    sanitized = re.sub(r'\s+', ' ', sanitized).strip()
    
    # Truncate if too long
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "..."
    
    return sanitized

def sanitize_company_name(name: str) -> str:
    """Sanitize company name"""
    if not name or not isinstance(name, str):
        return ""
    
    # Remove common suffixes and clean up
    suffixes = ['Inc', 'LLC', 'Corp', 'Corporation', 'Ltd', 'Limited', 'Company', 'Co.']
    
    cleaned = name.strip()
    for suffix in suffixes:
        cleaned = re.sub(rf'\s+{re.escape(suffix)}\s*$', '', cleaned, flags=re.IGNORECASE)
    
    return sanitize_text(cleaned, 100)

def validate_confidence_score(score: Union[int, float]) -> float:
    """Validate and normalize confidence score"""
    try:
        score = float(score)
        return max(0.0, min(1.0, score))
    except (ValueError, TypeError):
        return 0.0

def validate_relevance_score(score: Union[int, float]) -> int:
    """Validate and normalize relevance score"""
    try:
        score = int(score)
        return max(1, min(10, score))
    except (ValueError, TypeError):
        return 5

def clean_contact_info(contact_hints: str) -> str:
    """Clean and format contact information"""
    if not contact_hints or not isinstance(contact_hints, str):
        return "N/A"
    
    # Remove extra whitespace and normalize
    cleaned = re.sub(r'\s+', ' ', contact_hints.strip())
    
    # If it's just "N/A" or empty, return as is
    if cleaned.lower() in ['n/a', 'none', 'null', '']:
        return "N/A"
    
    return cleaned

def validate_industry(industry: str) -> str:
    """Validate and normalize industry name"""
    if not industry or not isinstance(industry, str):
        return "Technology"
    
    # Common industry mappings
    industry_mappings = {
        'tech': 'Technology',
        'saas': 'SaaS',
        'fintech': 'Fintech',
        'ecommerce': 'E-commerce',
        'e-commerce': 'E-commerce',
        'healthcare': 'Healthcare',
        'manufacturing': 'Manufacturing',
        'software': 'Software',
        'startup': 'Startup',
        'scaleup': 'Scale-up',
        'scale-up': 'Scale-up'
    }
    
    normalized = industry.strip().lower()
    return industry_mappings.get(normalized, industry.strip().title())

def safe_get(data: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Safely get value from dictionary"""
    try:
        return data.get(key, default)
    except (AttributeError, TypeError):
        return default

def format_phone_number(phone: str) -> str:
    """Format phone number for display"""
    if not phone or not isinstance(phone, str):
        return ""
    
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    elif len(digits) == 11 and digits[0] == '1':
        return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
    else:
        return phone

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length"""
    if not text or not isinstance(text, str):
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."

def validate_date_string(date_str: str) -> Optional[datetime]:
    """Validate and parse date string"""
    if not date_str or not isinstance(date_str, str):
        return None
    
    try:
        # Try common date formats
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        return None
    except Exception:
        return None

def create_safe_filename(filename: str) -> str:
    """Create a safe filename by removing invalid characters"""
    if not filename or not isinstance(filename, str):
        return "untitled"
    
    # Remove invalid characters
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove multiple underscores and trim
    safe_name = re.sub(r'_+', '_', safe_name).strip('_')
    
    # Ensure it's not empty
    if not safe_name:
        safe_name = "untitled"
    
    return safe_name

def log_error_with_context(error: Exception, context: str = ""):
    """Log error with context information"""
    logger.error(f"Error in {context}: {str(error)}", exc_info=True)

def validate_api_key(api_key: str) -> bool:
    """Validate API key format"""
    if not api_key or not isinstance(api_key, str):
        return False
    
    # Basic validation - should be non-empty and not contain spaces
    return bool(api_key.strip() and ' ' not in api_key.strip())

def normalize_whitespace(text: str) -> str:
    """Normalize whitespace in text"""
    if not text or not isinstance(text, str):
        return ""
    
    # Replace multiple whitespace with single space
    normalized = re.sub(r'\s+', ' ', text.strip())
    return normalized


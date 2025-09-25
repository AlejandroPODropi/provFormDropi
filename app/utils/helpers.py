"""
Utility functions for the application
"""

import re
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def generate_uuid() -> str:
    """Generate a new UUID string"""
    return str(uuid.uuid4())

def generate_short_id() -> str:
    """Generate a short ID for submissions"""
    return str(uuid.uuid4())[:8].upper()

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe storage
    Remove special characters and limit length
    """
    # Remove path separators and special characters
    clean_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Limit length (keep extension)
    if len(clean_name) > 100:
        name_part = clean_name[:95]
        extension = Path(clean_name).suffix
        clean_name = f"{name_part}{extension}"
    
    return clean_name

def validate_email(email: str) -> bool:
    """
    Validate email format
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def is_dropi_email(email: str) -> bool:
    """
    Check if email is from @dropi.co domain
    """
    return email.lower().endswith('@dropi.co')

def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    size_index = 0
    size = float(size_bytes)
    
    while size >= 1024.0 and size_index < len(size_names) - 1:
        size /= 1024.0
        size_index += 1
    
    return f"{size:.1f} {size_names[size_index]}"

def get_file_extension(filename: str) -> str:
    """
    Get file extension from filename
    """
    return Path(filename).suffix.lower().lstrip('.')

def is_allowed_file_type(filename: str, allowed_extensions: List[str]) -> bool:
    """
    Check if file type is allowed
    """
    extension = get_file_extension(filename)
    return extension in [ext.lower() for ext in allowed_extensions]

def utc_now() -> datetime:
    """
    Get current UTC datetime with timezone info
    """
    return datetime.now(timezone.utc)

def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S UTC") -> str:
    """
    Format datetime for display
    """
    if dt.tzinfo is None:
        # Assume UTC if no timezone info
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.strftime(format_str)

def parse_sort_params(sort_str: Optional[str]) -> Dict[str, str]:
    """
    Parse sort parameters from query string
    Format: "field1:asc,field2:desc"
    Returns: {"field1": "asc", "field2": "desc"}
    """
    if not sort_str:
        return {}
    
    sort_params = {}
    
    for param in sort_str.split(','):
        if ':' in param:
            field, direction = param.strip().split(':', 1)
            if direction.lower() in ['asc', 'desc']:
                sort_params[field.strip()] = direction.lower()
    
    return sort_params

def build_pagination_meta(
    total: int, 
    page: int, 
    per_page: int,
    endpoint: str,
    **query_params
) -> Dict[str, Any]:
    """
    Build pagination metadata
    """
    total_pages = (total + per_page - 1) // per_page
    has_prev = page > 1
    has_next = page < total_pages
    
    return {
        "total": total,
        "pages": total_pages,
        "page": page,
        "per_page": per_page,
        "has_prev": has_prev,
        "has_next": has_next,
        "prev_page": page - 1 if has_prev else None,
        "next_page": page + 1 if has_next else None,
    }

def mask_email(email: str) -> str:
    """
    Mask email for security (show only first 2 chars and domain)
    Example: jo***@dropi.co
    """
    if '@' not in email:
        return email
    
    local, domain = email.rsplit('@', 1)
    
    if len(local) <= 2:
        masked_local = local
    else:
        masked_local = f"{local[:2]}{'*' * (len(local) - 2)}"
    
    return f"{masked_local}@{domain}"

def clean_dict(data: Dict[str, Any], remove_none: bool = True, remove_empty: bool = False) -> Dict[str, Any]:
    """
    Clean dictionary by removing None/empty values
    """
    cleaned = {}
    
    for key, value in data.items():
        if remove_none and value is None:
            continue
        if remove_empty and value == "":
            continue
        cleaned[key] = value
    
    return cleaned

def convert_snake_to_camel(snake_str: str) -> str:
    """
    Convert snake_case to camelCase
    """
    components = snake_str.split('_')
    return components[0] + ''.join(word.capitalize() for word in components[1:])

def convert_camel_to_snake(camel_str: str) -> str:
    """
    Convert camelCase to snake_case
    """
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', camel_str).lower()

def extract_numbers_from_string(text: str) -> List[int]:
    """
    Extract all numbers from a string
    """
    return [int(match) for match in re.findall(r'\d+', text)]

def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
    """
    Truncate string to max length with suffix
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def generate_submission_code(submission_id: int) -> str:
    """
    Generate human-readable code for submission
    Format: DROPI-YYYY-NNNN (e.g., DROPI-2025-0001)
    """
    current_year = datetime.now().year
    return f"DROPI-{current_year}-{submission_id:04d}"

def validate_submission_code(code: str) -> Optional[int]:
    """
    Validate and extract submission ID from code
    Returns submission ID if valid, None if invalid
    """
    pattern = r'^DROPI-\d{4}-(\d{4})$'
    match = re.match(pattern, code)
    
    if match:
        return int(match.group(1))
    
    return None
"""
Utils module - Utility functions and dependencies
"""

from .dependencies import (
    get_current_user,
    get_current_active_user,
    get_admin_user,
    get_validator_or_admin,
    get_optional_current_user,
    CurrentUser,
    AdminUser,
    ValidatorUser,
    DatabaseSession,
    OptionalCurrentUser
)

from .helpers import (
    generate_uuid,
    generate_short_id,
    sanitize_filename,
    validate_email,
    is_dropi_email,
    format_file_size,
    get_file_extension,
    is_allowed_file_type,
    utc_now,
    format_datetime,
    parse_sort_params,
    build_pagination_meta,
    mask_email,
    clean_dict,
    convert_snake_to_camel,
    convert_camel_to_snake,
    extract_numbers_from_string,
    truncate_string,
    generate_submission_code,
    validate_submission_code
)

__all__ = [
    # Dependencies
    "get_current_user",
    "get_current_active_user", 
    "get_admin_user",
    "get_validator_or_admin",
    "get_optional_current_user",
    "CurrentUser",
    "AdminUser",
    "ValidatorUser", 
    "DatabaseSession",
    "OptionalCurrentUser",
    
    # Helpers
    "generate_uuid",
    "generate_short_id",
    "sanitize_filename",
    "validate_email",
    "is_dropi_email",
    "format_file_size", 
    "get_file_extension",
    "is_allowed_file_type",
    "utc_now",
    "format_datetime",
    "parse_sort_params",
    "build_pagination_meta",
    "mask_email",
    "clean_dict",
    "convert_snake_to_camel",
    "convert_camel_to_snake",
    "extract_numbers_from_string",
    "truncate_string",
    "generate_submission_code",
    "validate_submission_code"
]
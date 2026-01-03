"""
UDIN (Unique Document Identification Number) validation utilities
for CA firms in India.
"""

import re
from typing import Tuple

def validate_udin_format(udin: str) -> Tuple[bool, str]:
    """
    Validate the format of a UDIN.
    
    UDIN format in India:
    - 17 characters long
    - Starts with 11 alphanumeric characters (CA membership number + other details)
    - Followed by 6 digits (year + sequence)
    
    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    if not udin:
        return False, "UDIN cannot be empty"
    
    # Basic length check
    if len(udin) != 17:
        return False, f"UDIN must be exactly 17 characters, got {len(udin)}"
    
    # Check if it contains only alphanumeric characters
    if not re.match(r'^[A-Za-z0-9]+$', udin):
        return False, "UDIN can only contain alphanumeric characters"
    
    # More specific validation could be added based on actual UDIN structure
    # For now, we'll do basic validation
    
    return True, ""

def is_valid_udin(udin: str) -> bool:
    """
    Simple function to check if a UDIN is valid.
    
    Args:
        udin: The UDIN to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    is_valid, _ = validate_udin_format(udin)
    return is_valid
"""
Configuration settings for the CA Certificate Tracker application.
"""

import os

# Database configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', 'ca_certificates.db')

# Application settings
APP_NAME = "CA Certificate Tracker"
APP_VERSION = "1.0.0"
DEFAULT_ENCODING = 'utf-8'

# Certificate number format
# Format: {firm_id}-{type}-{sequential_number}
CERTIFICATE_NUMBER_FORMAT = "{firm_id}-{type}-{seq:03d}"

# Valid certificate types
VALID_CERTIFICATE_TYPES = [
    'AUDIT',
    'TAX',
    'COMP',
    'CO',
    'ROC',
    'OTHER'
]

# Maximum lengths for input fields
MAX_FIRM_NAME_LENGTH = 200
MAX_CLIENT_NAME_LENGTH = 200
MAX_DESCRIPTION_LENGTH = 1000
MAX_UDIN_LENGTH = 17  # Standard UDIN format in India
MAX_PHONE_LENGTH = 15
MAX_EMAIL_LENGTH = 100
MAX_REGISTRATION_NUMBER_LENGTH = 50
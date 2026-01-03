# CA Certificate Tracker

An internal office application for CA firms in India to track certificates with the following features:

- Track certificates firm-wise
- Add firm particulars
- Auto-numbering for certificates
- Link UDIN to certificates to prevent duplicates

## Features

1. **Firm Management**: Add and view firm details including name, address, registration number, contact person, phone, and email.

2. **Certificate Tracking**: Automatically generate unique certificate numbers for each firm with the format: `FIRMID-TYPE-NUMBER` (e.g., `1-AUDIT-001`).

3. **UDIN Assignment**: Assign Unique Document Identification Numbers (UDIN) to certificates with validation to ensure no duplicates.

4. **Certificate Types**: Support for different certificate types (e.g., audit, tax, compliance, etc.).

## Database Schema

The application uses SQLite to store data in two main tables:

- `firms`: Stores firm details
- `certificates`: Stores certificate details linked to firms

## Getting Started

1. Clone the repository or download the application files.

2. Run the application:
   ```bash
   python app.py
   ```

3. Follow the interactive menu to:
   - Add firms
   - Create certificates
   - View certificate details
   - Assign UDINs to certificates

## Usage

The application provides an interactive command-line interface with the following options:

1. **Add Firm**: Enter firm details to register a new firm in the system
2. **List Firms**: View all registered firms
3. **Add Certificate**: Create a new certificate for a specific firm with auto-generated number
4. **View Certificate**: Look up certificate details by certificate number
5. **List Certificates for Firm**: View all certificates for a specific firm
6. **Assign UDIN to Certificate**: Link a UDIN to an existing certificate
7. **Exit**: Close the application

## Data Validation

- Each firm name must be unique
- Each certificate number is unique and auto-generated
- Each UDIN must be unique across all certificates
- Certificate numbers follow the format: `{firm_id}-{type}-{sequential_number}`

## Security and Compliance

- The application is designed for internal use by CA firms in India
- Data is stored locally in an SQLite database
- UDIN assignment ensures compliance with regulatory requirements

## Technical Details

- Built with Python 3
- Uses SQLite for data storage (no external dependencies)
- No network connectivity required for basic operation
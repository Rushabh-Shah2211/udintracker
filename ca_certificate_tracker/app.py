#!/usr/bin/env python3
"""
CA Certificate Tracker Application
An internal office application for CA firms in India to track certificates.
Features:
- Track certificates firm-wise
- Add firm particulars
- Auto-numbering for certificates
- Link UDIN to certificates to prevent duplicates
"""

import sqlite3
from datetime import datetime
from typing import Optional, List, Dict
import os

# Import configuration
from config.config import DATABASE_PATH, CERTIFICATE_NUMBER_FORMAT, VALID_CERTIFICATE_TYPES
from utils.udin_validator import validate_udin_format

class DatabaseManager:
    """Manages database operations for the CA certificate tracker."""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create firms table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS firms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                address TEXT,
                registration_number TEXT,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create certificates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                firm_id INTEGER NOT NULL,
                certificate_number TEXT UNIQUE NOT NULL,
                certificate_type TEXT NOT NULL,
                client_name TEXT,
                description TEXT,
                udin TEXT UNIQUE,
                issue_date DATE DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (firm_id) REFERENCES firms (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_firm(self, name: str, address: str = None, registration_number: str = None, 
                 contact_person: str = None, phone: str = None, email: str = None) -> int:
        """Add a new firm to the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO firms (name, address, registration_number, contact_person, phone, email)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, address, registration_number, contact_person, phone, email))
            
            firm_id = cursor.lastrowid
            conn.commit()
            return firm_id
        except sqlite3.IntegrityError as e:
            if "name" in str(e):
                raise ValueError(f"Firm with name '{name}' already exists")
            else:
                raise e
        finally:
            conn.close()
    
    def get_all_firms(self) -> List[Dict]:
        """Retrieve all firms from the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM firms ORDER BY name')
        rows = cursor.fetchall()
        
        firms = []
        for row in rows:
            firms.append({
                'id': row[0],
                'name': row[1],
                'address': row[2],
                'registration_number': row[3],
                'contact_person': row[4],
                'phone': row[5],
                'email': row[6],
                'created_at': row[7]
            })
        
        conn.close()
        return firms
    
    def get_firm_by_id(self, firm_id: int) -> Optional[Dict]:
        """Retrieve a firm by its ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM firms WHERE id = ?', (firm_id,))
        row = cursor.fetchone()
        
        if row:
            firm = {
                'id': row[0],
                'name': row[1],
                'address': row[2],
                'registration_number': row[3],
                'contact_person': row[4],
                'phone': row[5],
                'email': row[6],
                'created_at': row[7]
            }
        else:
            firm = None
        
        conn.close()
        return firm
    
    def generate_certificate_number(self, firm_id: int, certificate_type: str) -> str:
        """Generate a unique certificate number for a firm."""
        # Validate certificate type
        if certificate_type.upper() not in VALID_CERTIFICATE_TYPES:
            # If not in valid types, use OTHER category
            certificate_type = 'OTHER'
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get the next certificate number for this firm
        cursor.execute('''
            SELECT COUNT(*) FROM certificates 
            WHERE firm_id = ?
        ''', (firm_id,))
        
        count = cursor.fetchone()[0]
        next_number = count + 1
        
        # Format using configuration: FIRMID-TYPE-NUMBER (e.g., 1-AUDIT-001)
        cert_number = CERTIFICATE_NUMBER_FORMAT.format(
            firm_id=firm_id,
            type=certificate_type.upper(),
            seq=next_number
        )
        
        conn.close()
        return cert_number
    
    def add_certificate(self, firm_id: int, certificate_type: str, client_name: str, 
                       description: str = None, udin: str = None) -> str:
        """Add a new certificate to the database."""
        # Validate UDIN format if provided
        if udin:
            is_valid, error_msg = validate_udin_format(udin)
            if not is_valid:
                raise ValueError(f"Invalid UDIN format: {error_msg}")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Generate certificate number
        cert_number = self.generate_certificate_number(firm_id, certificate_type)
        
        try:
            cursor.execute('''
                INSERT INTO certificates 
                (firm_id, certificate_number, certificate_type, client_name, description, udin)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (firm_id, cert_number, certificate_type, client_name, description, udin))
            
            conn.commit()
            return cert_number
        except sqlite3.IntegrityError as e:
            if "udin" in str(e):
                raise ValueError(f"UDIN '{udin}' is already used for another certificate")
            elif "certificate_number" in str(e):
                raise ValueError(f"Certificate number '{cert_number}' already exists")
            else:
                raise e
        finally:
            conn.close()
    
    def get_certificate_by_number(self, cert_number: str) -> Optional[Dict]:
        """Retrieve a certificate by its number."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.*, f.name as firm_name
            FROM certificates c
            JOIN firms f ON c.firm_id = f.id
            WHERE c.certificate_number = ?
        ''', (cert_number,))
        row = cursor.fetchone()
        
        if row:
            cert = {
                'id': row[0],
                'firm_id': row[1],
                'certificate_number': row[2],
                'certificate_type': row[3],
                'client_name': row[4],
                'description': row[5],
                'udin': row[6],
                'issue_date': row[7],
                'status': row[8],
                'created_at': row[9],
                'firm_name': row[10]
            }
        else:
            cert = None
        
        conn.close()
        return cert
    
    def get_certificates_by_firm(self, firm_id: int) -> List[Dict]:
        """Retrieve all certificates for a specific firm."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM certificates 
            WHERE firm_id = ?
            ORDER BY certificate_number
        ''', (firm_id,))
        rows = cursor.fetchall()
        
        certs = []
        for row in rows:
            certs.append({
                'id': row[0],
                'firm_id': row[1],
                'certificate_number': row[2],
                'certificate_type': row[3],
                'client_name': row[4],
                'description': row[5],
                'udin': row[6],
                'issue_date': row[7],
                'status': row[8],
                'created_at': row[9]
            })
        
        conn.close()
        return certs
    
    def update_udin(self, cert_number: str, udin: str) -> bool:
        """Update the UDIN for a certificate."""
        # Validate UDIN format
        is_valid, error_msg = validate_udin_format(udin)
        if not is_valid:
            raise ValueError(f"Invalid UDIN format: {error_msg}")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE certificates 
                SET udin = ? 
                WHERE certificate_number = ?
            ''', (udin, cert_number))
            
            if cursor.rowcount == 0:
                conn.close()
                return False
            
            conn.commit()
            return True
        except sqlite3.IntegrityError as e:
            if "udin" in str(e):
                raise ValueError(f"UDIN '{udin}' is already used for another certificate")
            else:
                raise e
        finally:
            conn.close()


class CertificateTracker:
    """Main application class for the CA certificate tracker."""
    
    def __init__(self):
        self.db = DatabaseManager()
    
    def add_firm(self, name: str, address: str = None, registration_number: str = None, 
                 contact_person: str = None, phone: str = None, email: str = None) -> int:
        """Add a new firm."""
        return self.db.add_firm(name, address, registration_number, contact_person, phone, email)
    
    def list_firms(self) -> List[Dict]:
        """List all firms."""
        return self.db.get_all_firms()
    
    def get_firm(self, firm_id: int) -> Optional[Dict]:
        """Get firm details by ID."""
        return self.db.get_firm_by_id(firm_id)
    
    def add_certificate(self, firm_id: int, certificate_type: str, client_name: str, 
                       description: str = None, udin: str = None) -> str:
        """Add a new certificate."""
        return self.db.add_certificate(firm_id, certificate_type, client_name, description, udin)
    
    def get_certificate(self, cert_number: str) -> Optional[Dict]:
        """Get certificate details by certificate number."""
        return self.db.get_certificate_by_number(cert_number)
    
    def get_certificates_for_firm(self, firm_id: int) -> List[Dict]:
        """Get all certificates for a specific firm."""
        return self.db.get_certificates_by_firm(firm_id)
    
    def assign_udin(self, cert_number: str, udin: str) -> bool:
        """Assign a UDIN to a certificate."""
        return self.db.update_udin(cert_number, udin)


def main():
    """Main function to demonstrate the application."""
    print("CA Certificate Tracker Application")
    print("=" * 40)
    
    tracker = CertificateTracker()
    
    while True:
        print("\nOptions:")
        print("1. Add Firm")
        print("2. List Firms")
        print("3. Add Certificate")
        print("4. View Certificate")
        print("5. List Certificates for Firm")
        print("6. Assign UDIN to Certificate")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == '1':
            print("\nAdding New Firm:")
            name = input("Firm Name: ").strip()
            address = input("Address (optional): ").strip() or None
            reg_no = input("Registration Number (optional): ").strip() or None
            contact_person = input("Contact Person (optional): ").strip() or None
            phone = input("Phone (optional): ").strip() or None
            email = input("Email (optional): ").strip() or None
            
            try:
                firm_id = tracker.add_firm(name, address, reg_no, contact_person, phone, email)
                print(f"Successfully added firm '{name}' with ID {firm_id}")
            except ValueError as e:
                print(f"Error: {e}")
        
        elif choice == '2':
            firms = tracker.list_firms()
            if firms:
                print("\nList of Firms:")
                print("-" * 80)
                for firm in firms:
                    print(f"ID: {firm['id']}, Name: {firm['name']}, Contact: {firm['contact_person'] or 'N/A'}")
            else:
                print("\nNo firms found.")
        
        elif choice == '3':
            firm_id = int(input("Firm ID: "))
            firm = tracker.get_firm(firm_id)
            if not firm:
                print(f"No firm found with ID {firm_id}")
                continue
            
            print(f"Adding certificate for firm: {firm['name']}")
            cert_type = input("Certificate Type (e.g., audit, tax, co): ").strip()
            client_name = input("Client Name: ").strip()
            description = input("Description (optional): ").strip() or None
            udin = input("UDIN (optional): ").strip() or None
            
            try:
                cert_number = tracker.add_certificate(firm_id, cert_type, client_name, description, udin)
                print(f"Successfully added certificate with number: {cert_number}")
            except ValueError as e:
                print(f"Error: {e}")
        
        elif choice == '4':
            cert_number = input("Certificate Number: ").strip()
            cert = tracker.get_certificate(cert_number)
            if cert:
                print(f"\nCertificate Details:")
                print(f"Number: {cert['certificate_number']}")
                print(f"Firm: {cert['firm_name']}")
                print(f"Type: {cert['certificate_type']}")
                print(f"Client: {cert['client_name']}")
                print(f"Description: {cert['description'] or 'N/A'}")
                print(f"UDIN: {cert['udin'] or 'Not assigned'}")
                print(f"Issue Date: {cert['issue_date']}")
            else:
                print("Certificate not found.")
        
        elif choice == '5':
            firm_id = int(input("Firm ID: "))
            firm = tracker.get_firm(firm_id)
            if not firm:
                print(f"No firm found with ID {firm_id}")
                continue
            
            certs = tracker.get_certificates_for_firm(firm_id)
            if certs:
                print(f"\nCertificates for {firm['name']}:")
                print("-" * 80)
                for cert in certs:
                    print(f"Number: {cert['certificate_number']}, Type: {cert['certificate_type']}, "
                          f"Client: {cert['client_name']}, UDIN: {cert['udin'] or 'Not assigned'}")
            else:
                print(f"No certificates found for firm ID {firm_id}")
        
        elif choice == '6':
            cert_number = input("Certificate Number: ").strip()
            cert = tracker.get_certificate(cert_number)
            if not cert:
                print("Certificate not found.")
                continue
            
            if cert['udin']:
                print(f"This certificate already has a UDIN: {cert['udin']}")
                update = input("Do you want to update it? (y/n): ").strip().lower()
                if update != 'y':
                    continue
            
            udin = input("Enter new UDIN: ").strip()
            try:
                success = tracker.assign_udin(cert_number, udin)
                if success:
                    print(f"Successfully assigned UDIN '{udin}' to certificate '{cert_number}'")
                else:
                    print("Failed to assign UDIN")
            except ValueError as e:
                print(f"Error: {e}")
        
        elif choice == '7':
            print("Thank you for using CA Certificate Tracker!")
            break
        
        else:
            print("Invalid choice. Please enter a number between 1-7.")


if __name__ == "__main__":
    main()
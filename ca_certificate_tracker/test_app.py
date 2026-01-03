#!/usr/bin/env python3
"""
Test script for CA Certificate Tracker Application
"""

import os
import sys
import sqlite3
from app import CertificateTracker
from utils.udin_validator import validate_udin_format

def test_basic_functionality():
    """Test basic functionality of the application."""
    print("Testing CA Certificate Tracker Application...")
    
    # Create a fresh tracker instance
    tracker = CertificateTracker()
    
    # Test 1: Add a firm
    print("\n1. Testing firm addition...")
    try:
        firm_id = tracker.add_firm(
            name="ABC & Associates",
            address="123 Business Street, Mumbai",
            registration_number="F123456",
            contact_person="Mr. Sharma",
            phone="9876543210",
            email="contact@abcassoc.com"
        )
        print(f"   ✓ Successfully added firm with ID: {firm_id}")
    except Exception as e:
        print(f"   ✗ Failed to add firm: {e}")
        return False
    
    # Test 2: Retrieve the firm
    print("\n2. Testing firm retrieval...")
    try:
        firm = tracker.get_firm(firm_id)
        if firm and firm['name'] == "ABC & Associates":
            print(f"   ✓ Successfully retrieved firm: {firm['name']}")
        else:
            print("   ✗ Failed to retrieve correct firm")
            return False
    except Exception as e:
        print(f"   ✗ Failed to retrieve firm: {e}")
        return False
    
    # Test 3: List firms
    print("\n3. Testing firm listing...")
    try:
        firms = tracker.list_firms()
        if len(firms) > 0:
            print(f"   ✓ Successfully listed firms, found {len(firms)} firm(s)")
        else:
            print("   ✗ No firms found in listing")
            return False
    except Exception as e:
        print(f"   ✗ Failed to list firms: {e}")
        return False
    
    # Test 4: Add a certificate
    print("\n4. Testing certificate addition...")
    try:
        cert_number = tracker.add_certificate(
            firm_id=firm_id,
            certificate_type="AUDIT",
            client_name="XYZ Corporation",
            description="Annual Financial Audit for FY 2023-24"
        )
        print(f"   ✓ Successfully added certificate with number: {cert_number}")
    except Exception as e:
        print(f"   ✗ Failed to add certificate: {e}")
        return False
    
    # Test 5: Add a certificate with UDIN
    print("\n5. Testing certificate addition with UDIN...")
    try:
        cert_number_with_udin = tracker.add_certificate(
            firm_id=firm_id,
            certificate_type="TAX",
            client_name="PQR Ltd",
            description="Tax Compliance Certificate",
            udin="12345678901234567"  # Valid format UDIN
        )
        print(f"   ✓ Successfully added certificate with UDIN: {cert_number_with_udin}")
    except Exception as e:
        print(f"   ✗ Failed to add certificate with UDIN: {e}")
        return False
    
    # Test 6: Retrieve certificate
    print("\n6. Testing certificate retrieval...")
    try:
        cert = tracker.get_certificate(cert_number)
        if cert and cert['certificate_number'] == cert_number:
            print(f"   ✓ Successfully retrieved certificate: {cert['certificate_number']}")
        else:
            print("   ✗ Failed to retrieve correct certificate")
            return False
    except Exception as e:
        print(f"   ✗ Failed to retrieve certificate: {e}")
        return False
    
    # Test 7: List certificates for firm
    print("\n7. Testing certificate listing for firm...")
    try:
        certs = tracker.get_certificates_for_firm(firm_id)
        if len(certs) >= 2:  # We added 2 certificates
            print(f"   ✓ Successfully listed certificates for firm, found {len(certs)} certificate(s)")
        else:
            print(f"   ✗ Expected at least 2 certificates, found {len(certs)}")
            return False
    except Exception as e:
        print(f"   ✗ Failed to list certificates for firm: {e}")
        return False
    
    # Test 8: Test UDIN validation
    print("\n8. Testing UDIN validation...")
    try:
        # Valid UDIN
        is_valid, msg = validate_udin_format("12345678901234567")
        if is_valid:
            print("   ✓ Valid UDIN correctly validated")
        else:
            print(f"   ✗ Valid UDIN incorrectly rejected: {msg}")
            return False
        
        # Invalid UDIN (wrong length)
        is_valid, msg = validate_udin_format("12345")
        if not is_valid:
            print("   ✓ Invalid UDIN (wrong length) correctly rejected")
        else:
            print("   ✗ Invalid UDIN (wrong length) incorrectly accepted")
            return False
        
        # Invalid UDIN (non-alphanumeric)
        is_valid, msg = validate_udin_format("1234567890@234567")
        if not is_valid:
            print("   ✓ Invalid UDIN (non-alphanumeric) correctly rejected")
        else:
            print("   ✗ Invalid UDIN (non-alphanumeric) incorrectly accepted")
            return False
    except Exception as e:
        print(f"   ✗ Failed UDIN validation test: {e}")
        return False
    
    # Test 9: Update UDIN for existing certificate
    print("\n9. Testing UDIN assignment to existing certificate...")
    try:
        success = tracker.assign_udin(cert_number, "76543210987654321")
        if success:
            print(f"   ✓ Successfully assigned UDIN to certificate {cert_number}")
        else:
            print(f"   ✗ Failed to assign UDIN to certificate {cert_number}")
            return False
    except Exception as e:
        print(f"   ✗ Failed to assign UDIN: {e}")
        return False
    
    # Test 10: Try to add certificate with duplicate UDIN (should fail)
    print("\n10. Testing duplicate UDIN prevention...")
    try:
        try:
            tracker.add_certificate(
                firm_id=firm_id,
                certificate_type="COMP",
                client_name="Duplicate Test",
                udin="12345678901234567"  # Same UDIN as before
            )
            print("   ✗ Duplicate UDIN was incorrectly allowed")
            return False
        except ValueError:
            print("   ✓ Duplicate UDIN correctly rejected")
    except Exception as e:
        print(f"   ✗ Unexpected error during duplicate UDIN test: {e}")
        return False
    
    print("\n✓ All tests passed! The CA Certificate Tracker application is working correctly.")
    return True

if __name__ == "__main__":
    success = test_basic_functionality()
    if success:
        print("\n🎉 Application testing completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Application testing failed!")
        sys.exit(1)
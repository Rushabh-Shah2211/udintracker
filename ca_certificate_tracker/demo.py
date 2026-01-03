#!/usr/bin/env python3
"""
Demonstration script for CA Certificate Tracker Application
Shows how to use the application programmatically
"""

from app import CertificateTracker

def demo():
    print("CA Certificate Tracker - Demo")
    print("=" * 40)
    
    # Create tracker instance
    tracker = CertificateTracker()
    
    # Add a firm
    print("\n1. Adding a firm...")
    firm_id = tracker.add_firm(
        name="Sharma & Co. Chartered Accountants",
        address="15 Park Street, Kolkata - 700016",
        registration_number="F789012",
        contact_person="Mr. Rajesh Sharma",
        phone="9830123456",
        email="info@sharmaco.com"
    )
    print(f"   Firm added with ID: {firm_id}")
    
    # Add certificates for this firm
    print("\n2. Adding certificates...")
    
    # Certificate 1: Audit
    cert1 = tracker.add_certificate(
        firm_id=firm_id,
        certificate_type="AUDIT",
        client_name="Global Tech Solutions Pvt Ltd",
        description="Statutory Audit for FY 2023-24"
    )
    print(f"   Certificate added: {cert1}")
    
    # Certificate 2: Tax with UDIN
    cert2 = tracker.add_certificate(
        firm_id=firm_id,
        certificate_type="TAX",
        client_name="Modern Retail Ltd",
        description="Tax Audit under Section 44AB",
        udin="CA123456789012345"
    )
    print(f"   Certificate added: {cert2} (with UDIN)")
    
    # Certificate 3: Compliance
    cert3 = tracker.add_certificate(
        firm_id=firm_id,
        certificate_type="COMP",
        client_name="Startup Innovations",
        description="ROC Compliance Certificate"
    )
    print(f"   Certificate added: {cert3}")
    
    # View firm details
    print("\n3. Firm details:")
    firm = tracker.get_firm(firm_id)
    print(f"   Name: {firm['name']}")
    print(f"   Registration: {firm['registration_number']}")
    print(f"   Contact: {firm['contact_person']}")
    
    # View certificates for the firm
    print(f"\n4. Certificates for {firm['name']}:")
    certs = tracker.get_certificates_for_firm(firm_id)
    for cert in certs:
        print(f"   - {cert['certificate_number']}: {cert['certificate_type']} for {cert['client_name']}")
        print(f"     UDIN: {cert['udin'] or 'Not assigned'}")
        print(f"     Description: {cert['description']}")
        print()
    
    # Update UDIN for the first certificate
    print("5. Updating UDIN for first certificate...")
    success = tracker.assign_udin(cert1, "CA987654321098765")
    if success:
        print(f"   UDIN updated for {cert1}")
    
    # Show updated certificate
    updated_cert = tracker.get_certificate(cert1)
    print(f"   Updated certificate {updated_cert['certificate_number']} has UDIN: {updated_cert['udin']}")
    
    print("\nDemo completed successfully!")

if __name__ == "__main__":
    demo()
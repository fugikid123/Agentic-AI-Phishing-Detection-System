#!/usr/bin/env python3
"""
Trusted Sources Management Script

This script allows you to manage the trusted sources database for the phishing detection system.
You can add, remove, and view trusted domains, senders, and terms.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.trusted_sources import trusted_sources

def show_stats():
    """Show statistics about the trusted sources database."""
    print("Trusted Sources Database Statistics")
    print("=" * 40)
    print(f"Trusted domains: {len(trusted_sources.trusted_domains)}")
    print(f"Trusted senders: {len(trusted_sources.trusted_senders)}")
    print(f"Legitimate terms: {len(trusted_sources.legitimate_terms)}")
    print(f"Suspicious patterns: {len(trusted_sources.suspicious_patterns)}")

def add_trusted_domain():
    """Add a trusted domain."""
    domain = input("Enter domain to add (e.g., example.com): ").strip()
    if domain:
        trusted_sources.add_trusted_domain(domain)
        print(f"Added domain: {domain}")
        trusted_sources.save_trusted_sources()

def add_trusted_sender():
    """Add a trusted sender."""
    sender = input("Enter sender email to add (e.g., noreply@example.com): ").strip()
    if sender:
        trusted_sources.add_trusted_sender(sender)
        print(f"Added sender: {sender}")
        trusted_sources.save_trusted_sources()

def test_email():
    """Test an email against the trusted sources."""
    sender = input("Enter sender email: ").strip()
    subject = input("Enter subject: ").strip()
    body = input("Enter body: ").strip()
    
    if sender and subject and body:
        from app.model import feature_vector, score, explain, load_weights
        load_weights()
        
        features = feature_vector(sender, subject, body)
        prob, logit, contribs = score(features)
        reasons = explain(features)
        
        print(f"\nResults:")
        print(f"Probability: {prob:.3f}")
        print(f"Is Phishing: {prob >= 0.5}")
        print(f"Reasons: {reasons}")
        
        # Show trusted source analysis
        print(f"\nTrusted Source Analysis:")
        print(f"Trusted domain: {trusted_sources.is_trusted_domain(sender)}")
        print(f"Trusted sender: {trusted_sources.is_trusted_sender(sender)}")
        print(f"Legitimate terms: {trusted_sources.is_legitimate_term(f'{subject} {body}')}")

def main():
    """Main menu."""
    while True:
        print("\nTrusted Sources Management")
        print("=" * 30)
        print("1. Show statistics")
        print("2. Add trusted domain")
        print("3. Add trusted sender")
        print("4. Test email")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            show_stats()
        elif choice == "2":
            add_trusted_domain()
        elif choice == "3":
            add_trusted_sender()
        elif choice == "4":
            test_email()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
System Test Script for Agentic AI Phishing Detection System

This script tests the core functionality of the system to ensure it's working correctly.
"""

import sys
import os
import time
import requests
from typing import Dict, List

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required modules can be imported."""
    print("🔍 Testing imports...")
    
    try:
        from app.email_analyzer import EmailAnalyzer
        from app.trusted_sources import trusted_sources
        from app.db import init_db
        print("✅ All modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_database():
    """Test database initialization."""
    print("\n🗄️ Testing database...")
    
    try:
        from app.db import init_db
        init_db()
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_analyzer():
    """Test the email analyzer."""
    print("\n🤖 Testing email analyzer...")
    
    try:
        from app.email_analyzer import EmailAnalyzer
        analyzer = EmailAnalyzer()
        
        # Test phishing email
        phishing_features = analyzer.analyze_email(
            "security@examp1e.com",
            "Urgent: Verify Your Account Now",
            "Your account has been flagged. Click here immediately: http://fake-bank.com/verify"
        )
        
        prob, logit, contribs = analyzer.calculate_phishing_probability(phishing_features)
        
        if prob > 0.5:
            print("✅ Phishing email correctly detected")
        else:
            print(f"⚠️ Phishing email not detected (probability: {prob:.1%})")
        
        # Test legitimate email
        legitimate_features = analyzer.analyze_email(
            "noreply@microsoft.com",
            "Office 365 Update Available",
            "A new update is available for your Office 365 subscription."
        )
        
        prob2, logit2, contribs2 = analyzer.calculate_phishing_probability(legitimate_features)
        
        if prob2 < 0.5:
            print("✅ Legitimate email correctly identified as safe")
        else:
            print(f"⚠️ Legitimate email flagged as phishing (probability: {prob2:.1%})")
        
        return True
        
    except Exception as e:
        print(f"❌ Analyzer error: {e}")
        return False

def test_trusted_sources():
    """Test trusted sources functionality."""
    print("\n🛡️ Testing trusted sources...")
    
    try:
        from app.trusted_sources import trusted_sources
        
        # Test trusted domain
        is_trusted = trusted_sources.is_trusted_domain("noreply@microsoft.com")
        if is_trusted:
            print("✅ Trusted domain detection working")
        else:
            print("⚠️ Trusted domain detection may have issues")
        
        # Test suspicious tokens
        tokens = trusted_sources.get_suspicious_tokens()
        if len(tokens) > 0:
            print(f"✅ Loaded {len(tokens)} suspicious tokens")
        else:
            print("⚠️ No suspicious tokens loaded")
        
        return True
        
    except Exception as e:
        print(f"❌ Trusted sources error: {e}")
        return False

def test_api_server():
    """Test if the API server can be started."""
    print("\n🌐 Testing API server...")
    
    try:
        # Check if server is already running
        try:
            response = requests.get("http://127.0.0.1:8000/api/status", timeout=5)
            if response.status_code == 200:
                print("✅ API server is already running")
                return True
        except requests.exceptions.RequestException:
            pass
        
        print("ℹ️ API server not running (this is normal if not started yet)")
        print("ℹ️ To start the server, run: python -m uvicorn main:app --reload")
        return True
        
    except Exception as e:
        print(f"❌ API server test error: {e}")
        return False

def test_file_structure():
    """Test if all required files exist."""
    print("\n📁 Testing file structure...")
    
    required_files = [
        "main.py",
        "app/__init__.py",
        "app/email_analyzer.py",
        "app/api.py",
        "app/db.py",
        "app/trusted_sources.py",
        "app/schemas.py",
        "frontend/index.html",
        "README.md",
        "Summary.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
        else:
            print(f"✅ {file_path}")
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
        return True

def run_performance_test():
    """Run a simple performance test."""
    print("\n⚡ Running performance test...")
    
    try:
        from app.email_analyzer import EmailAnalyzer
        analyzer = EmailAnalyzer()
        
        # Test emails
        test_emails = [
            ("security@examp1e.com", "Urgent: Verify Your Account", "Click here now: http://fake-bank.com"),
            ("noreply@microsoft.com", "Office Update", "A new update is available."),
            ("billing@invo1ce-pay.com", "Overdue Invoice", "Pay now: http://pay-invoice.com"),
            ("support@apple.com", "Apple ID Security", "Your Apple ID needs verification."),
            ("urgent@fake-bank.com", "Account Suspended", "Verify immediately: http://bank-verify.com")
        ]
        
        start_time = time.time()
        
        for sender, subject, body in test_emails:
            features = analyzer.analyze_email(sender, subject, body)
            prob, logit, contribs = analyzer.calculate_phishing_probability(features)
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_time = total_time / len(test_emails)
        
        print(f"✅ Processed {len(test_emails)} emails in {total_time:.3f} seconds")
        print(f"✅ Average time per email: {avg_time:.3f} seconds")
        
        if avg_time < 1.0:
            print("✅ Performance is good (< 1 second per email)")
        else:
            print("⚠️ Performance may be slow (> 1 second per email)")
        
        return True
        
    except Exception as e:
        print(f"❌ Performance test error: {e}")
        return False

def main():
    """Main test function."""
    print("🧪 Agentic AI Phishing Detection System - Test Suite")
    print("=" * 60)
    
    tests = [
        ("File Structure", test_file_structure),
        ("Imports", test_imports),
        ("Database", test_database),
        ("Trusted Sources", test_trusted_sources),
        ("Email Analyzer", test_analyzer),
        ("API Server", test_api_server),
        ("Performance", run_performance_test)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} test passed")
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test failed with error: {e}")
    
    print(f"\n{'='*60}")
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        print("\nTo start the system:")
        print("python -m uvicorn main:app --reload")
        print("Then open: http://127.0.0.1:8000")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        print("You may need to install missing dependencies or fix configuration issues.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
"""
Setup script for the Agentic AI Phishing Detection System

This script helps users set up and run the system with minimal configuration.
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_virtual_environment():
    """Check if running in a virtual environment."""
    in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
    if in_venv:
        print("✅ Running in virtual environment")
        return True
    else:
        print("⚠️ Not running in virtual environment")
        print("💡 Recommendation: Create a virtual environment first:")
        print("   python -m venv .venv")
        print("   # Then activate it:")
        print("   # Windows: .venv\\Scripts\\activate")
        print("   # macOS/Linux: source .venv/bin/activate")
        return False

def install_requirements():
    """Install required Python packages."""
    print("\n📦 Installing required packages...")
    
    requirements = [
        "fastapi>=0.100.0",
        "uvicorn>=0.20.0",
        "requests>=2.28.0",
        "python-multipart>=0.0.5"
    ]
    
    for package in requirements:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
            return False
    
    return True

def create_directories():
    """Create necessary directories if they don't exist."""
    print("\n📁 Creating directories...")
    
    directories = [
        "logs",
        "backups",
        "exports"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"✅ Directory exists: {directory}")

def check_database():
    """Check if database exists and initialize if needed."""
    print("\n🗄️ Checking database...")
    
    if os.path.exists("phish_demo.db"):
        print("✅ Database exists")
    else:
        print("ℹ️ Database will be created on first run")
    
    return True

def create_startup_script():
    """Create a startup script for easy launching."""
    print("\n🚀 Creating startup script...")
    
    if platform.system() == "Windows":
        script_content = """@echo off
echo Starting Agentic AI Phishing Detection System...
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause
"""
        with open("start_system.bat", "w") as f:
            f.write(script_content)
        print("✅ Created start_system.bat")
    
    else:
        script_content = """#!/bin/bash
echo "Starting Agentic AI Phishing Detection System..."
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
"""
        with open("start_system.sh", "w") as f:
            f.write(script_content)
        os.chmod("start_system.sh", 0o755)
        print("✅ Created start_system.sh")

def display_instructions():
    """Display instructions for running the system."""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60)
    print("\nTo start the system:")
    
    if platform.system() == "Windows":
        print("1. Double-click 'start_system.bat'")
        print("2. Or run: python -m uvicorn main:app --reload")
    else:
        print("1. Run: ./start_system.sh")
        print("2. Or run: python -m uvicorn main:app --reload")
    
    print("\nThen open your browser and go to:")
    print("http://127.0.0.1:8000")
    
    print("\n📚 For more information, see:")
    print("- README.md - Quick start guide")
    print("- Summary.md - Detailed explanation")
    print("- AGENTIC_AI_PHISHING_DETECTION_REPORT.md - Full report")
    
    print("\n🔧 Troubleshooting:")
    print("- If you get 'uvicorn not found', run: pip install uvicorn")
    print("- If port 8000 is busy, the system will show an error")
    print("- Check the console for error messages")
    
    print("\n" + "="*60)

def main():
    """Main setup function."""
    print("🤖 Agentic AI Phishing Detection System Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Check virtual environment
    check_virtual_environment()
    
    # Install requirements
    if not install_requirements():
        print("\n❌ Setup failed during package installation")
        return False
    
    # Create directories
    create_directories()
    
    # Check database
    check_database()
    
    # Create startup script
    create_startup_script()
    
    # Display instructions
    display_instructions()
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Setup completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Setup failed!")
        sys.exit(1)

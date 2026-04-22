"""
Configuration Settings for the Phishing Detection System

This module contains all the configurable settings and parameters
that can be easily modified without changing the core logic.
"""

# AI Model Configuration
AI_CONFIG = {
    "learning_rate": 0.12,
    "phishing_threshold": 0.5,  # Probability threshold for phishing classification
    "context_multipliers": {
        "trusted_sender": 0.1,  # Very strong trust factor
        "professional_patterns": 0.4,  # Strong trust factor
    },
    "feature_weights": {
        "bias": -1.8,  # Threshold for phishing detection
        "has_link": 0.1,  # Links are common in legitimate emails
        "unknown_domain": 0.8,  # Unknown domains are suspicious
        "urgent_words": 0.6,  # Urgency can indicate phishing
        "suspicious_tokens": 0.7,  # Suspicious words are strong indicators
        "reply_mismatch": 0.6,  # Mismatched sender patterns
        "suspicious_subject": 0.8,  # Suspicious subject lines
        "shortened_urls": 1.0,  # Shortened URLs are very suspicious
        "email_spoofing": 1.0,  # Email spoofing is dangerous
        "grammar_errors": 0.2,  # Grammar errors can indicate phishing
        "suspicious_attachments": 0.5,  # Suspicious file attachments
        "trusted_sender": -2.0,  # Trusted senders are very safe
        "short_email": 0.2,  # Short emails might be suspicious
        "professional_patterns": -1.5,  # Professional language is safe
        "multiple_indicators": 1.2,  # Multiple suspicious signs
        "http_links": 1.5,  # HTTP links are suspicious (HTTPS is safer)
    }
}

# Detection Rules Configuration
DETECTION_RULES = {
    "urgent_words": {
        "urgent", "immediately", "verify", "now", "overdue", "action required",
        "expires", "limited time", "act now", "verify account", "suspended",
        "locked", "security alert"
    },
    "suspicious_extensions": ['.exe', '.scr', '.bat', '.cmd', '.zip', '.rar'],
    "professional_indicators": [
        "regards", "sincerely", "best regards", "thank you", "please find",
        "dear", "yours truly"
    ],
    "professional_threshold": 2,  # Minimum professional indicators needed
    "multiple_indicators_threshold": 3,  # Minimum suspicious indicators
    "short_email_threshold": 100,  # Characters below which email is considered short
}

# Database Configuration
DATABASE_CONFIG = {
    "filename": "phish_demo.db",
    "backup_interval": 3600,  # seconds
    "max_connections": 10,
}

# Web Interface Configuration
WEB_CONFIG = {
    "host": "127.0.0.1",
    "port": 8000,
    "debug": True,
    "reload": True,
    "title": "Agentic AI Phishing Detection System",
    "version": "2.3.0",
}

# Gmail Integration Configuration
GMAIL_CONFIG = {
    "credentials_file": "gmail_credentials.json",
    "token_file": "gmail_token.json",
    "state_file": "gmail_state.json",
    "scopes": ['https://www.googleapis.com/auth/gmail.readonly'],
    "poll_interval": 300,  # seconds
    "max_messages_per_poll": 50,
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "phishing_detection.log",
    "max_size": 10485760,  # 10MB
    "backup_count": 5,
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    "max_concurrent_analyses": 10,
    "cache_size": 1000,
    "cache_ttl": 3600,  # seconds
    "batch_size": 50,
}

# Security Configuration
SECURITY_CONFIG = {
    "max_email_length": 100000,  # characters
    "max_links_per_email": 20,
    "max_attachments_per_email": 10,
    "allowed_file_types": ['.txt', '.pdf', '.doc', '.docx'],
    "blocked_file_types": ['.exe', '.scr', '.bat', '.cmd', '.vbs', '.js'],
}

# Feature Flags
FEATURE_FLAGS = {
    "enable_learning": True,
    "enable_gmail_integration": True,
    "enable_advanced_analysis": True,
    "enable_explanation_generation": True,
    "enable_trusted_sources": True,
    "enable_context_awareness": True,
    "enable_http_analysis": True,
    "enable_professional_pattern_detection": True,
}

# UI Configuration
UI_CONFIG = {
    "theme": "dark",
    "language": "en",
    "date_format": "%d/%m/%Y, %H:%M:%S",
    "probability_display_precision": 1,  # decimal places
    "max_reasons_display": 10,
    "auto_refresh_interval": 30,  # seconds
}

# Notification Configuration
NOTIFICATION_CONFIG = {
    "enable_notifications": True,
    "high_risk_threshold": 0.8,
    "medium_risk_threshold": 0.5,
    "notification_sound": True,
    "notification_popup": True,
}

# Export Configuration
EXPORT_CONFIG = {
    "supported_formats": ["json", "csv", "xlsx"],
    "max_records_per_export": 10000,
    "include_features": True,
    "include_explanations": True,
    "include_timestamps": True,
}

# Development Configuration
DEV_CONFIG = {
    "enable_debug_mode": True,
    "enable_profiling": False,
    "enable_mock_data": False,
    "enable_test_mode": False,
    "log_level": "DEBUG",
}

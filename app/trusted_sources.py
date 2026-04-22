"""
Trusted Sources Management Module

This module handles loading and managing trusted sources, domains, and business terms
to improve phishing detection accuracy and reduce false positives.
"""

import json
import os
from typing import Dict, List, Set, Tuple
from pathlib import Path

# Get the path to the trusted_sources.json file
TRUSTED_SOURCES_PATH = Path(__file__).parent.parent / "trusted_sources.json"

class TrustedSourcesManager:
    """Manages trusted sources, domains, and business terms for phishing detection."""
    
    def __init__(self):
        self.trusted_domains: Set[str] = set()
        self.trusted_senders: Set[str] = set()
        self.legitimate_terms: Set[str] = set()
        self.suspicious_patterns: Dict[str, List[str]] = {}
        self.context_rules: Dict = {}
        self.load_trusted_sources()
    
    def load_trusted_sources(self):
        """Load trusted sources from JSON file."""
        try:
            if TRUSTED_SOURCES_PATH.exists():
                with open(TRUSTED_SOURCES_PATH, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Load trusted domains
                for category, domains in data.get("trusted_domains", {}).items():
                    self.trusted_domains.update(domains)
                
                # Load trusted senders
                for category, senders in data.get("trusted_senders", {}).items():
                    self.trusted_senders.update(senders)
                
                # Load legitimate terms
                for category, terms in data.get("legitimate_business_terms", {}).items():
                    self.legitimate_terms.update(terms)
                
                # Load suspicious patterns
                self.suspicious_patterns = data.get("suspicious_patterns", {})
                
                # Load context rules
                self.context_rules = data.get("context_rules", {})
                
                print(f"Loaded {len(self.trusted_domains)} trusted domains, {len(self.trusted_senders)} trusted senders")
            else:
                print("Warning: trusted_sources.json not found, using defaults")
                self._load_defaults()
        except Exception as e:
            print(f"Error loading trusted sources: {e}")
            self._load_defaults()
    
    def _load_defaults(self):
        """Load default trusted sources if JSON file is not available."""
        self.trusted_domains = {
            "gmail.com", "outlook.com", "yahoo.com", "hotmail.com",
            "microsoft.com", "apple.com", "google.com", "amazon.com",
            "mcdonalds.com", "mcdonalds.com.au", "maccas.com.au"
        }
        self.trusted_senders = {
            "noreply@microsoft.com", "noreply@apple.com", "noreply@google.com",
            "noreply@mcdonalds.com", "noreply@mcdonalds.com.au"
        }
        self.legitimate_terms = {
            "order confirmation", "receipt", "invoice", "payment confirmation",
            "regards", "sincerely", "thank you", "please find"
        }
        self.suspicious_patterns = {
            "high_risk_subjects": ["urgent action required", "verify account now"],
            "high_risk_tokens": ["password reset", "verify account"],
            "suspicious_domains": ["bit.ly", "tinyurl.com"],
            "spoofing_patterns": ["support", "security", "noreply"]
        }
        self.context_rules = {
            "trust_multipliers": {"trusted_domain": 0.1, "trusted_sender": 0.05},
            "suspicion_multipliers": {"multiple_indicators": 1.8},
            "thresholds": {"phishing_threshold": 0.5}
        }
    
    def is_trusted_domain(self, email: str) -> bool:
        """Check if email domain is trusted."""
        if not email or '@' not in email:
            return False
        domain = email.split('@')[1].lower()
        return domain in self.trusted_domains
    
    def is_trusted_sender(self, email: str) -> bool:
        """Check if sender email is in trusted senders list."""
        if not email:
            return False
        return email.lower() in self.trusted_senders
    
    def is_legitimate_term(self, text: str) -> bool:
        """Check if text contains legitimate business terms."""
        text_lower = text.lower()
        return any(term in text_lower for term in self.legitimate_terms)
    
    def get_suspicious_subjects(self) -> List[str]:
        """Get list of suspicious subject patterns."""
        return self.suspicious_patterns.get("high_risk_subjects", [])
    
    def get_suspicious_tokens(self) -> List[str]:
        """Get list of suspicious token patterns."""
        return self.suspicious_patterns.get("high_risk_tokens", [])
    
    def get_suspicious_domains(self) -> List[str]:
        """Get list of suspicious domain patterns."""
        return self.suspicious_patterns.get("suspicious_domains", [])
    
    def get_spoofing_patterns(self) -> List[str]:
        """Get list of spoofing patterns."""
        return self.suspicious_patterns.get("spoofing_patterns", [])
    
    def get_trust_multiplier(self, key: str) -> float:
        """Get trust multiplier for context scoring."""
        return self.context_rules.get("trust_multipliers", {}).get(key, 1.0)
    
    def get_suspicion_multiplier(self, key: str) -> float:
        """Get suspicion multiplier for context scoring."""
        return self.context_rules.get("suspicion_multipliers", {}).get(key, 1.0)
    
    def get_threshold(self, key: str) -> float:
        """Get threshold value for classification."""
        return self.context_rules.get("thresholds", {}).get(key, 0.5)
    
    def add_trusted_domain(self, domain: str):
        """Add a domain to trusted domains list."""
        self.trusted_domains.add(domain.lower())
    
    def add_trusted_sender(self, sender: str):
        """Add a sender to trusted senders list."""
        self.trusted_senders.add(sender.lower())
    
    def remove_trusted_domain(self, domain: str):
        """Remove a domain from trusted domains list."""
        self.trusted_domains.discard(domain.lower())
    
    def remove_trusted_sender(self, sender: str):
        """Remove a sender from trusted senders list."""
        self.trusted_senders.discard(sender.lower())
    
    def save_trusted_sources(self):
        """Save current trusted sources to JSON file."""
        try:
            data = {
                "trusted_domains": {
                    "all": list(self.trusted_domains)
                },
                "trusted_senders": {
                    "all": list(self.trusted_senders)
                },
                "legitimate_business_terms": {
                    "all": list(self.legitimate_terms)
                },
                "suspicious_patterns": self.suspicious_patterns,
                "context_rules": self.context_rules
            }
            
            with open(TRUSTED_SOURCES_PATH, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print("Trusted sources saved successfully")
        except Exception as e:
            print(f"Error saving trusted sources: {e}")

# Global instance
trusted_sources = TrustedSourcesManager()

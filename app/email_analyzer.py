"""
Email Analysis Engine - The AI Brain for Phishing Detection

This module contains the core AI logic for analyzing emails and detecting phishing attempts.
It uses machine learning techniques to identify suspicious patterns and make decisions.
"""

import math
import re
from typing import Dict, List, Tuple
from .db import get_current_weights, set_current_weights
from .trusted_sources import trusted_sources


class EmailAnalyzer:
    """
    The main AI engine that analyzes emails for phishing attempts.
    
    This class handles all the logic for:
    - Extracting features from emails
    - Calculating phishing probability
    - Learning from feedback
    - Explaining decisions
    """
    
    def __init__(self):
        """Initialize the analyzer with default settings."""
        self.feature_names = [
            "has_link", "unknown_domain", "urgent_words", "suspicious_tokens", 
            "reply_mismatch", "suspicious_subject", "shortened_urls", 
            "email_spoofing", "grammar_errors", "suspicious_attachments",
            "trusted_sender", "short_email", "professional_patterns", 
            "multiple_indicators", "http_links"
        ]
        
        self.default_weights = {
            "bias": -1.8,  # Threshold for phishing detection, assuming safe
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
        
        self.learning_rate = 0.12
        self.current_weights = {}
        self.load_weights()
    
    def load_weights(self):
        """Load the current AI model weights from the database."""
        stored_weights = get_current_weights()
        if stored_weights is None or len(stored_weights) == 0:
            self.current_weights = self.default_weights.copy()
            set_current_weights(self.current_weights)
        else:
            self.current_weights = stored_weights
    
    def save_weights(self):
        """Save the current AI model weights to the database."""
        set_current_weights(self.current_weights)
    
    def extract_links(self, text: str) -> List[str]:
        """Extract all links from email text."""
        link_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        return re.findall(link_pattern, text)
    
    def get_domain_from_url(self, url: str) -> str:
        """Extract domain name from a URL."""
        try:
            # Remove protocol and get domain
            domain = url.split('://')[1].split('/')[0].split('?')[0]
            return domain.lower()
        except:
            return ""
    
    def is_trusted_sender(self, sender_email: str) -> bool:
        """Check if the sender is in our trusted list."""
        return trusted_sources.is_trusted_sender(sender_email)
    
    def is_trusted_domain(self, sender_email: str) -> bool:
        """Check if the sender's domain is trusted."""
        return trusted_sources.is_trusted_domain(sender_email)
    
    def analyze_email(self, sender_email: str, subject: str, body: str) -> Dict:
        """
        Analyze an email and extract all relevant features.
        
        Args:
            sender_email: The sender's email address
            subject: The email subject line
            body: The email body content
            
        Returns:
            Dictionary containing all extracted features
        """
        # Combine all text for analysis
        full_text = f"{subject} {body}".lower()
        
        # Extract features
        features = self._extract_basic_features(sender_email, subject, body, full_text)
        features.update(self._extract_advanced_features(sender_email, subject, body, full_text))
        
        return features
    
    def _extract_basic_features(self, sender_email: str, subject: str, body: str, full_text: str) -> Dict:
        """Extract basic features like links, urgency, and suspicious content."""
        features = {}
        
        # Link analysis
        links = self.extract_links(full_text)
        features["has_link"] = 1.0 if links else 0.0
        
        # HTTP vs HTTPS analysis
        features["http_links"] = 0.0
        if links:
            for link in links:
                if link.startswith('http://') and not link.startswith('https://'):
                    features["http_links"] = 1.0
                    break
        
        # Domain analysis
        features["unknown_domain"] = 0.0
        features["shortened_urls"] = 0.0
        
        for link in links:
            domain = self.get_domain_from_url(link)
            if domain:
                if any(short_domain in domain for short_domain in trusted_sources.get_suspicious_domains()):
                    features["shortened_urls"] = 1.0
                elif not any(domain.endswith(trusted_domain) for trusted_domain in trusted_sources.trusted_domains):
                    # Check if it's a subdomain of a trusted domain
                    is_trusted_subdomain = any(domain.endswith('.' + trusted_domain) 
                                            for trusted_domain in trusted_sources.trusted_domains)
                    if not is_trusted_subdomain:
                        features["unknown_domain"] = 1.0
        
        # Content analysis
        urgent_words = {"urgent", "immediately", "verify", "now", "overdue", "action required", 
                       "expires", "limited time", "act now", "verify account", "suspended", 
                       "locked", "security alert"}
        features["urgent_words"] = 1.0 if any(word in full_text for word in urgent_words) else 0.0
        
        suspicious_tokens = trusted_sources.get_suspicious_tokens()
        features["suspicious_tokens"] = 1.0 if any(token in full_text for token in suspicious_tokens) else 0.0
        
        # Subject analysis
        suspicious_subjects = trusted_sources.get_suspicious_subjects()
        features["suspicious_subject"] = 1.0 if any(subj in subject.lower() for subj in suspicious_subjects) else 0.0
        
        return features
    
    def _extract_advanced_features(self, sender_email: str, subject: str, body: str, full_text: str) -> Dict:
        """Extract advanced features like sender trust and professional patterns."""
        features = {}
        
        # Sender analysis
        features["trusted_sender"] = 1.0 if self.is_trusted_sender(sender_email) else 0.0
        features["trusted_domain"] = 1.0 if self.is_trusted_domain(sender_email) else 0.0
        
        # Email length analysis
        features["short_email"] = 1.0 if len(body) < 100 else 0.0
        
        # Professional patterns (only for trusted senders)
        features["professional_patterns"] = 0.0
        if self.is_trusted_sender(sender_email) or self.is_trusted_domain(sender_email):
            professional_indicators = ["regards", "sincerely", "best regards", "thank you", 
                                     "please find", "dear", "yours truly"]
            professional_count = sum(1 for pattern in professional_indicators if pattern in full_text)
            if professional_count >= 2:
                features["professional_patterns"] = 1.0
        
        # Email spoofing detection
        features["email_spoofing"] = 0.0
        if sender_email and '@' in sender_email:
            domain = sender_email.split('@')[1].lower()
            spoofing_patterns = trusted_sources.get_spoofing_patterns()
            if any(pattern in domain for pattern in spoofing_patterns):
                features["email_spoofing"] = 1.0
        
        # Grammar error detection
        features["grammar_errors"] = 0.0
        if re.search(r'\b(ur|u|thru|nite|pls|thx|fwd|re:)\b', full_text):
            features["grammar_errors"] = 1.0
        elif len(re.findall(r'[!]{2,}', full_text)) > 2:
            features["grammar_errors"] = 1.0
        
        # Suspicious attachments
        features["suspicious_attachments"] = 0.0
        suspicious_extensions = ['.exe', '.scr', '.bat', '.cmd', '.zip', '.rar']
        if any(ext in full_text for ext in suspicious_extensions):
            features["suspicious_attachments"] = 1.0
        
        # Reply mismatch detection
        features["reply_mismatch"] = 0.0
        if re.search(r'@gmail\.com|@outlook\.com|@yahoo\.com', sender_email.lower()):
            if any(keyword in full_text for keyword in ["bank", "microsoft", "apple", "university", "admin", "support", "security"]):
                features["reply_mismatch"] = 1.0
        
        # Multiple indicators
        suspicious_count = sum([
            features.get("urgent_words", 0),
            features.get("suspicious_tokens", 0),
            features.get("unknown_domain", 0),
            features.get("shortened_urls", 0),
            features.get("email_spoofing", 0),
            features.get("grammar_errors", 0),
            features.get("suspicious_attachments", 0)
        ])
        features["multiple_indicators"] = 1.0 if suspicious_count >= 3 else 0.0
        
        return features
    
    def calculate_phishing_probability(self, features: Dict) -> Tuple[float, float, Dict]:
        """
        Calculate the probability that an email is phishing.
        
        Args:
            features: Dictionary of extracted features
            
        Returns:
            Tuple of (probability, logit_score, contributions)
        """
        # Start with bias
        logit_score = self.current_weights["bias"]
        contributions = {"bias": self.current_weights["bias"]}
        
        # Apply context-aware adjustments
        context_multiplier = 1.0
        
        # If trusted sender, dramatically reduce suspicion
        if features.get("trusted_sender", 0) > 0:
            context_multiplier *= 0.1  # Very strong trust factor
        
        # If professional patterns, reduce suspicion
        if features.get("professional_patterns", 0) > 0:
            context_multiplier *= 0.4  # Strong trust factor
        
        # Calculate weighted sum
        for feature_name in self.feature_names:
            if feature_name in features and feature_name in self.current_weights:
                weight = self.current_weights[feature_name]
                value = features[feature_name]
                contribution = weight * value * context_multiplier
                logit_score += contribution
                contributions[feature_name] = contribution
        
        # Convert to probability using sigmoid function
        probability = 1 / (1 + math.exp(-logit_score))
        
        return probability, logit_score, contributions
    
    def explain_decision(self, features: Dict) -> List[str]:
        """
        Generate human-readable explanations for the AI's decision.
        
        Args:
            features: Dictionary of extracted features
            
        Returns:
            List of explanation strings
        """
        explanations = []
        
        # Positive indicators (suspicious)
        if features.get("has_link", 0) > 0:
            explanations.append("Contains links")
        if features.get("unknown_domain", 0) > 0:
            explanations.append("Links to unknown/suspicious domain")
        if features.get("urgent_words", 0) > 0:
            explanations.append("Uses urgency language")
        if features.get("suspicious_tokens", 0) > 0:
            explanations.append("Contains suspicious terms")
        if features.get("reply_mismatch", 0) > 0:
            explanations.append("Sender/email mismatch pattern")
        if features.get("suspicious_subject", 0) > 0:
            explanations.append("Suspicious subject line")
        if features.get("shortened_urls", 0) > 0:
            explanations.append("Contains shortened URLs")
        if features.get("email_spoofing", 0) > 0:
            explanations.append("Email address spoofing detected")
        if features.get("grammar_errors", 0) > 0:
            explanations.append("Poor grammar/spelling")
        if features.get("suspicious_attachments", 0) > 0:
            explanations.append("Suspicious file attachments")
        if features.get("short_email", 0) > 0:
            explanations.append("Very short email content")
        if features.get("multiple_indicators", 0) > 0:
            explanations.append("Multiple suspicious indicators present")
        if features.get("http_links", 0) > 0:
            explanations.append("Contains insecure HTTP links (legitimate businesses use HTTPS)")
        
        # Negative indicators (trust factors)
        if features.get("trusted_sender", 0) > 0:
            explanations.append("From trusted sender")
        if features.get("professional_patterns", 0) > 0:
            explanations.append("Professional email formatting")
        
        return explanations
    
    def learn_from_feedback(self, features: Dict, predicted_probability: float, correct_label: int) -> Dict:
        """
        Learn from user feedback to improve future predictions.
        
        Args:
            features: Dictionary of extracted features
            predicted_probability: The AI's predicted probability
            correct_label: The correct label (0 for safe, 1 for phishing)
            
        Returns:
            Dictionary of weight changes made
        """
        # Calculate prediction error
        error = correct_label - predicted_probability
        
        # Update weights using gradient descent
        weight_changes = {}
        for feature_name in self.feature_names:
            if feature_name in features and feature_name in self.current_weights:
                old_weight = self.current_weights[feature_name]
                feature_value = features[feature_name]
                weight_change = self.learning_rate * error * feature_value
                new_weight = old_weight + weight_change
                self.current_weights[feature_name] = new_weight
                weight_changes[feature_name] = weight_change
        
        # Save updated weights
        self.save_weights()
        
        return weight_changes


# Create a global instance for backward compatibility
analyzer = EmailAnalyzer()

# Legacy function wrappers for backward compatibility
def load_weights():
    """Load the AI model weights."""
    analyzer.load_weights()

def feature_vector(sender_email: str, subject: str, body: str) -> Dict:
    """Extract features from an email."""
    return analyzer.analyze_email(sender_email, subject, body)

def score(features: Dict) -> Tuple[float, float, Dict]:
    """Calculate phishing probability."""
    return analyzer.calculate_phishing_probability(features)

def explain(features: Dict) -> List[str]:
    """Generate explanations for the decision."""
    return analyzer.explain_decision(features)

def update_weights(features: Dict, predicted_prob: float, correct_label: int) -> Dict:
    """Learn from feedback."""
    return analyzer.learn_from_feedback(features, predicted_prob, correct_label)

# Legacy constants for backward compatibility
MODEL = analyzer.current_weights
FEATURES = analyzer.feature_names
DEFAULT_MODEL = analyzer.default_weights
LEARNING_RATE = analyzer.learning_rate

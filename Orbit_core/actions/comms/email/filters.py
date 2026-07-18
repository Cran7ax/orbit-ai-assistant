"""
Email filtering logic - Priority detection and content filtering
"""
from typing import List, Dict, Set
import logging
import re

logger = logging.getLogger('orbit.comms.email.filters')


class EmailFilter:
    """
    Email filtering and priority detection
    Identifies priority emails based on keywords, senders, and rules
    """
    
    def __init__(self, settings):
        """
        Initialize email filter with settings
        
        Args:
            settings: Settings object (can contain custom filter rules)
        """
        self.settings = settings
        
        # Default priority keywords (case-insensitive)
        self.priority_keywords = {
            'urgent', 'asap', 'important', 'critical', 'emergency',
            'action required', 'immediate', 'deadline', 'priority',
            'time sensitive', 'needs attention', 'please review'
        }
        
        # Default VIP senders (can be customized)
        self.vip_senders: Set[str] = set()
        
        # Spam indicators
        self.spam_keywords = {
            'lottery', 'winner', 'congratulations', 'free money',
            'click here now', 'limited time', 'act now', 'viagra',
            'casino', 'nigerian prince', 'inheritance', 'claim your prize'
        }
        
        logger.info("EmailFilter initialized")
    
    def add_vip_sender(self, email_address: str):
        """Add email address to VIP list"""
        self.vip_senders.add(email_address.lower())
        logger.info(f"Added VIP sender: {email_address}")
    
    def remove_vip_sender(self, email_address: str):
        """Remove email address from VIP list"""
        self.vip_senders.discard(email_address.lower())
        logger.info(f"Removed VIP sender: {email_address}")
    
    def is_priority(self, email: Dict) -> bool:
        """
        Check if email is high priority
        
        Args:
            email: Email dictionary from EmailReader
        
        Returns:
            bool: True if email is priority
        """
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        from_addr = email.get('from', '').lower()
        
        # Check VIP senders
        if self._is_vip_sender(from_addr):
            logger.info(f"Priority email from VIP: {from_addr}")
            return True
        
        # Check priority keywords in subject
        if any(keyword in subject for keyword in self.priority_keywords):
            logger.info(f"Priority email (subject keyword): {email.get('subject')}")
            return True
        
        # Check priority keywords in body (first 500 chars)
        body_preview = body[:500]
        if any(keyword in body_preview for keyword in self.priority_keywords):
            logger.info(f"Priority email (body keyword): {email.get('subject')}")
            return True
        
        return False
    
    def _is_vip_sender(self, from_addr: str) -> bool:
        """Check if sender is VIP"""
        # Extract email from "Name <email@domain.com>" format
        if '<' in from_addr:
            from_addr = from_addr.split('<')[1].split('>')[0].lower()
        
        return from_addr in self.vip_senders
    
    def filter_priority_emails(self, emails: List[Dict]) -> List[Dict]:
        """
        Filter list of emails to only priority ones
        
        Args:
            emails: List of email dictionaries
        
        Returns:
            List of priority emails
        """
        priority_emails = [email for email in emails if self.is_priority(email)]
        logger.info(f"Found {len(priority_emails)} priority emails out of {len(emails)}")
        return priority_emails
    
    def is_spam(self, email: Dict) -> bool:
        """
        Check if email is likely spam
        
        Args:
            email: Email dictionary from EmailReader
        
        Returns:
            bool: True if email is likely spam
        """
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        
        # Count spam indicators
        spam_count = 0
        
        # Check spam keywords
        spam_count += sum(1 for keyword in self.spam_keywords 
                         if keyword in subject or keyword in body[:500])
        
        # Check for excessive caps (more than 50% of subject)
        if subject and sum(1 for c in subject if c.isupper()) > len(subject) * 0.5:
            spam_count += 2
        
        # Check for excessive exclamation marks
        if subject.count('!') > 2:
            spam_count += 1
        
        # Check for suspicious domains
        from_addr = email.get('from', '').lower()
        suspicious_domains = ['.xyz', '.top', '.online', '.info']
        if any(domain in from_addr for domain in suspicious_domains):
            spam_count += 1
        
        is_spam = spam_count >= 3
        if is_spam:
            logger.warning(f"Spam detected: {email.get('subject')} (score: {spam_count})")
        
        return is_spam
    
    def filter_spam(self, emails: List[Dict]) -> List[Dict]:
        """
        Remove spam emails from list
        
        Args:
            emails: List of email dictionaries
        
        Returns:
            List of non-spam emails
        """
        clean_emails = [email for email in emails if not self.is_spam(email)]
        spam_count = len(emails) - len(clean_emails)
        if spam_count > 0:
            logger.info(f"Filtered out {spam_count} spam emails")
        return clean_emails
    
    def filter_by_sender(self, emails: List[Dict], sender_pattern: str) -> List[Dict]:
        """
        Filter emails by sender (supports regex)
        
        Args:
            emails: List of email dictionaries
            sender_pattern: Sender email pattern (can be regex)
        
        Returns:
            List of matching emails
        """
        try:
            pattern = re.compile(sender_pattern, re.IGNORECASE)
            matching_emails = []
            
            for email in emails:
                from_addr = email.get('from', '')
                if pattern.search(from_addr):
                    matching_emails.append(email)
            
            logger.info(f"Filtered {len(matching_emails)} emails from sender pattern: {sender_pattern}")
            return matching_emails
            
        except re.error as e:
            logger.error(f"Invalid sender pattern: {sender_pattern}, error: {e}")
            return []
    
    def filter_by_subject(self, emails: List[Dict], subject_pattern: str) -> List[Dict]:
        """
        Filter emails by subject (supports regex)
        
        Args:
            emails: List of email dictionaries
            subject_pattern: Subject pattern (can be regex)
        
        Returns:
            List of matching emails
        """
        try:
            pattern = re.compile(subject_pattern, re.IGNORECASE)
            matching_emails = []
            
            for email in emails:
                subject = email.get('subject', '')
                if pattern.search(subject):
                    matching_emails.append(email)
            
            logger.info(f"Filtered {len(matching_emails)} emails with subject pattern: {subject_pattern}")
            return matching_emails
            
        except re.error as e:
            logger.error(f"Invalid subject pattern: {subject_pattern}, error: {e}")
            return []
    
    def get_emails_with_attachments(self, emails: List[Dict]) -> List[Dict]:
        """Filter emails that have attachments"""
        with_attachments = [email for email in emails if email.get('has_attachments')]
        logger.info(f"Found {len(with_attachments)} emails with attachments")
        return with_attachments

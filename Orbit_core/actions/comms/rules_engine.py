"""
Rules Engine - YAML-based notification and action triggers
"""
import yaml
from pathlib import Path
from typing import List, Dict, Optional
import logging
import re

logger = logging.getLogger('orbit.comms.rules')


class RulesEngine:
    """
    YAML-based rules engine for triggering actions based on email content
    Rules can trigger notifications, auto-replies, forwarding, etc.
    """
    
    def __init__(self, settings):
        """
        Initialize rules engine
        
        Args:
            settings: Settings object
        """
        self.settings = settings
        self.rules = []
        
        # Load rules from YAML
        self._load_rules()
        
        logger.info(f"RulesEngine initialized with {len(self.rules)} rules")
    
    def _load_rules(self):
        """Load rules from config/rules.yaml"""
        rules_path = Path(__file__).parent / 'config' / 'rules.yaml'
        
        if not rules_path.exists():
            logger.warning(f"Rules file not found: {rules_path}")
            # Create default rules
            self._create_default_rules(rules_path)
            return
        
        try:
            with open(rules_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            if data and 'rules' in data:
                self.rules = data['rules']
                logger.info(f"Loaded {len(self.rules)} rules from {rules_path}")
            else:
                logger.warning("No rules found in rules.yaml")
                
        except Exception as e:
            logger.error(f"Error loading rules: {e}")
    
    def _create_default_rules(self, rules_path: Path):
        """Create default rules file"""
        default_rules = {
            'rules': [
                {
                    'name': 'High Priority Boss Emails',
                    'enabled': True,
                    'conditions': {
                        'from_contains': ['boss@company.com', 'ceo@company.com'],
                        'subject_keywords': []
                    },
                    'actions': {
                        'mark_priority': True,
                        'desktop_notification': True,
                        'telegram_notification': True,
                        'sms_alert': False
                    }
                },
                {
                    'name': 'Urgent Keywords',
                    'enabled': True,
                    'conditions': {
                        'subject_keywords': ['urgent', 'asap', 'critical', 'emergency'],
                        'body_keywords': []
                    },
                    'actions': {
                        'mark_priority': True,
                        'desktop_notification': True,
                        'telegram_notification': False,
                        'sms_alert': False
                    }
                },
                {
                    'name': 'Meeting Invites',
                    'enabled': True,
                    'conditions': {
                        'subject_keywords': ['meeting', 'invite', 'calendar'],
                        'from_contains': []
                    },
                    'actions': {
                        'mark_priority': False,
                        'desktop_notification': True,
                        'telegram_notification': False,
                        'auto_reply': False
                    }
                }
            ]
        }
        
        try:
            rules_path.parent.mkdir(parents=True, exist_ok=True)
            with open(rules_path, 'w', encoding='utf-8') as f:
                yaml.dump(default_rules, f, default_flow_style=False)
            
            self.rules = default_rules['rules']
            logger.info(f"Created default rules file: {rules_path}")
            
        except Exception as e:
            logger.error(f"Error creating default rules: {e}")
    
    def evaluate_email(self, email: Dict) -> List[Dict]:
        """
        Evaluate email against all rules
        
        Args:
            email: Email dictionary from EmailReader
        
        Returns:
            List of matching rules with their actions
        """
        matching_rules = []
        
        for rule in self.rules:
            if not rule.get('enabled', True):
                continue
            
            if self._check_conditions(email, rule.get('conditions', {})):
                matching_rules.append(rule)
                logger.info(f"Email matched rule: {rule.get('name', 'Unnamed')}")
        
        return matching_rules
    
    def _check_conditions(self, email: Dict, conditions: Dict) -> bool:
        """
        Check if email matches rule conditions
        
        Args:
            email: Email dictionary
            conditions: Rule conditions dict
        
        Returns:
            bool: True if all conditions match
        """
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        from_addr = email.get('from', '').lower()
        
        # Check from_contains
        from_patterns = conditions.get('from_contains', [])
        if from_patterns:
            if not any(pattern.lower() in from_addr for pattern in from_patterns):
                return False
        
        # Check subject_keywords
        subject_keywords = conditions.get('subject_keywords', [])
        if subject_keywords:
            if not any(keyword.lower() in subject for keyword in subject_keywords):
                return False
        
        # Check body_keywords
        body_keywords = conditions.get('body_keywords', [])
        if body_keywords:
            body_preview = body[:1000]  # First 1000 chars
            if not any(keyword.lower() in body_preview for keyword in body_keywords):
                return False
        
        # Check subject_regex
        subject_regex = conditions.get('subject_regex')
        if subject_regex:
            try:
                if not re.search(subject_regex, subject, re.IGNORECASE):
                    return False
            except re.error as e:
                logger.error(f"Invalid regex pattern: {subject_regex}, error: {e}")
                return False
        
        # Check has_attachments
        require_attachments = conditions.get('has_attachments')
        if require_attachments is not None:
            if email.get('has_attachments', False) != require_attachments:
                return False
        
        return True
    
    def get_actions(self, rules: List[Dict]) -> Dict[str, bool]:
        """
        Extract actions from matching rules
        
        Args:
            rules: List of matching rule dictionaries
        
        Returns:
            Dict of actions to perform (merged from all rules)
        """
        merged_actions = {
            'mark_priority': False,
            'desktop_notification': False,
            'telegram_notification': False,
            'sms_alert': False,
            'auto_reply': False,
            'forward_to': []
        }
        
        for rule in rules:
            actions = rule.get('actions', {})
            
            # Merge actions (any True makes it True)
            for key in ['mark_priority', 'desktop_notification', 'telegram_notification', 'sms_alert', 'auto_reply']:
                if actions.get(key):
                    merged_actions[key] = True
            
            # Merge forward_to lists
            forward_to = actions.get('forward_to', [])
            if forward_to:
                merged_actions['forward_to'].extend(forward_to)
        
        return merged_actions
    
    def add_rule(self, rule: Dict):
        """
        Add new rule programmatically
        
        Args:
            rule: Rule dictionary with name, conditions, and actions
        """
        self.rules.append(rule)
        logger.info(f"Added rule: {rule.get('name', 'Unnamed')}")
    
    def reload_rules(self):
        """Reload rules from YAML file"""
        self.rules = []
        self._load_rules()
        logger.info("Rules reloaded")
    
    def get_all_rules(self) -> List[Dict]:
        """Get all rules"""
        return self.rules.copy()
    
    def enable_rule(self, rule_name: str):
        """Enable rule by name"""
        for rule in self.rules:
            if rule.get('name') == rule_name:
                rule['enabled'] = True
                logger.info(f"Enabled rule: {rule_name}")
                return
    
    def disable_rule(self, rule_name: str):
        """Disable rule by name"""
        for rule in self.rules:
            if rule.get('name') == rule_name:
                rule['enabled'] = False
                logger.info(f"Disabled rule: {rule_name}")
                return

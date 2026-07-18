"""
Orbit Communications Manager - Central orchestrator for all communication services
"""
import asyncio
from typing import List, Dict, Optional
import logging

from .email.imap_handler import EmailReader
from .email.smtp_handler import EmailSender
from .email.filters import EmailFilter
from .email.summarizer import EmailSummarizer
from .telegram.telegram_bot import TelegramBot
from .sms.sms_sender import TwilioSender
from .notifications.desktop_notify import DesktopNotify
from .rules_engine import RulesEngine

logger = logging.getLogger('orbit.comms.manager')


class OrbitCommsManager:
    """
    Central manager for Orbit communications system
    Orchestrates email reading, filtering, summarization, and notifications
    """
    
    def __init__(self, settings, llm_router, memory_store=None):
        """
        Initialize communications manager with all services
        
        Args:
            settings: Settings object with all credentials
            llm_router: LLMRouter instance for AI features
            memory_store: Optional MemoryStore for caching
        """
        self.settings = settings
        self.llm_router = llm_router
        self.memory_store = memory_store
        
        # Initialize all service modules
        logger.info("Initializing Orbit Communications Manager...")
        
        self.email_reader = EmailReader(settings)
        self.email_sender = EmailSender(settings)
        self.email_filter = EmailFilter(settings)
        self.email_summarizer = EmailSummarizer(settings, llm_router)
        
        self.telegram_bot = TelegramBot(settings)
        self.twilio_sender = TwilioSender(settings)
        self.desktop_notify = DesktopNotify(settings)
        
        self.rules_engine = RulesEngine(settings)
        
        # State tracking
        self.last_run_time = None
        self.total_emails_processed = 0
        self.total_notifications_sent = 0
        
        logger.info("✅ OrbitCommsManager fully initialized")
    
    async def run_cycle(
        self,
        unread_only: bool = True,
        limit: int = 20,
        notify: bool = True
    ) -> Dict[str, any]:
        """
        Main processing cycle - fetch, filter, summarize, and notify
        
        Args:
            unread_only: Only process unread emails
            limit: Maximum emails to fetch
            notify: Send notifications
        
        Returns:
            Dict with cycle results
        """
        logger.info(f"Starting communication cycle (unread_only={unread_only}, limit={limit})")
        
        results = {
            'emails_fetched': 0,
            'priority_emails': 0,
            'notifications_sent': 0,
            'errors': []
        }
        
        try:
            # Step 1: Fetch emails
            emails = await self.fetch_new_emails(unread_only=unread_only, limit=limit)
            results['emails_fetched'] = len(emails)
            
            if not emails:
                logger.info("No new emails to process")
                return results
            
            # Step 2: Filter spam
            clean_emails = self.email_filter.filter_spam(emails)
            spam_count = len(emails) - len(clean_emails)
            if spam_count > 0:
                logger.info(f"Filtered {spam_count} spam emails")
            
            # Step 3: Identify priority emails
            priority_emails = self.email_filter.filter_priority_emails(clean_emails)
            results['priority_emails'] = len(priority_emails)
            
            # Step 4: Apply rules engine
            for email in clean_emails:
                matching_rules = self.rules_engine.evaluate_email(email)
                if matching_rules:
                    actions = self.rules_engine.get_actions(matching_rules)
                    await self._execute_rule_actions(email, actions, notify)
            
            # Step 5: Process priority emails
            if priority_emails and notify:
                await self._process_priority_emails(priority_emails)
                results['notifications_sent'] += len(priority_emails)
            
            # Update stats
            self.total_emails_processed += len(clean_emails)
            
            logger.info(f"Cycle complete: {results['emails_fetched']} fetched, "
                       f"{results['priority_emails']} priority, "
                       f"{results['notifications_sent']} notifications")
            
        except Exception as e:
            logger.error(f"Error in communication cycle: {e}")
            results['errors'].append(str(e))
        
        return results
    
    async def fetch_new_emails(
        self,
        folder: str = 'INBOX',
        unread_only: bool = True,
        limit: int = 20
    ) -> List[Dict]:
        """
        Fetch new emails
        
        Args:
            folder: IMAP folder to fetch from
            unread_only: Only fetch unread emails
            limit: Maximum emails to fetch
        
        Returns:
            List of email dictionaries
        """
        try:
            emails = await self.email_reader.fetch_emails(
                folder=folder,
                unread_only=unread_only,
                limit=limit
            )
            logger.info(f"Fetched {len(emails)} emails from {folder}")
            return emails
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []
    
    async def _process_priority_emails(self, emails: List[Dict]):
        """Process priority emails with notifications and summaries"""
        for email in emails:
            try:
                # Generate summary
                summary = await self.email_summarizer.summarize_email(email)
                email['summary'] = summary
                
                # Extract action items
                action_items = await self.email_summarizer.extract_action_items(email)
                email['action_items'] = action_items
                
                # Send notifications
                await self._send_notifications(email, priority=True)
                
                # Cache summary if memory store available
                if self.memory_store:
                    await self._cache_email_summary(email)
                
            except Exception as e:
                logger.error(f"Error processing priority email: {e}")
    
    async def _execute_rule_actions(
        self,
        email: Dict,
        actions: Dict,
        notify: bool
    ):
        """Execute actions from rules engine"""
        try:
            if actions.get('mark_priority'):
                logger.info(f"Rule marked email as priority: {email.get('subject')}")
            
            if notify:
                if actions.get('desktop_notification'):
                    self.desktop_notify.notify_new_email(email, priority=actions.get('mark_priority', False))
                
                if actions.get('telegram_notification') and self.telegram_bot.is_configured():
                    await self.telegram_bot.send_email_notification(email, priority=actions.get('mark_priority', False))
                
                if actions.get('sms_alert') and self.twilio_sender.is_configured():
                    # SMS requires phone number - get from settings
                    phone = getattr(self.settings, 'ALERT_PHONE_NUMBER', None)
                    if phone:
                        await self.twilio_sender.send_email_alert(phone, email, priority=actions.get('mark_priority', False))
            
            if actions.get('auto_reply'):
                # Send auto-reply
                await self.email_sender.send_auto_reply(email.get('from', ''))
            
            if actions.get('forward_to'):
                # Forward email to specified addresses
                for recipient in actions['forward_to']:
                    await self._forward_email(email, recipient)
            
        except Exception as e:
            logger.error(f"Error executing rule actions: {e}")
    
    async def _send_notifications(self, email: Dict, priority: bool = False):
        """Send notifications via all configured channels"""
        self.total_notifications_sent += 1
        
        # Desktop notification
        self.desktop_notify.notify_new_email(email, priority=priority)
        
        # Telegram notification
        if self.telegram_bot.is_configured():
            await self.telegram_bot.send_email_notification(email, priority=priority)
            
            # Send action items if any
            if email.get('action_items'):
                await self.telegram_bot.send_action_items(
                    email['action_items'],
                    email.get('subject', '')
                )
    
    async def _forward_email(self, email: Dict, to: str):
        """Forward email to specified address"""
        try:
            subject = f"Fwd: {email.get('subject', 'No subject')}"
            body = f"---------- Forwarded message ---------\n"
            body += f"From: {email.get('from', 'Unknown')}\n"
            body += f"Subject: {email.get('subject', 'No subject')}\n\n"
            body += email.get('body', '')
            
            await self.email_sender.send_email(
                to=to,
                subject=subject,
                body=body
            )
            logger.info(f"Forwarded email to {to}")
        except Exception as e:
            logger.error(f"Error forwarding email: {e}")
    
    async def _cache_email_summary(self, email: Dict):
        """Cache email summary in memory store"""
        try:
            if self.memory_store:
                email_id = email.get('id', '')
                summary = email.get('summary', '')
                
                # Store in memory (implementation depends on MemoryStore API)
                # This is a placeholder - adjust based on actual MemoryStore interface
                logger.info(f"Cached summary for email {email_id}")
        except Exception as e:
            logger.error(f"Error caching summary: {e}")
    
    async def send_email_manual(
        self,
        to: str,
        subject: str,
        body: str,
        **kwargs
    ) -> bool:
        """
        Manually send email
        
        Args:
            to: Recipient email
            subject: Email subject
            body: Email body
            **kwargs: Additional arguments (cc, bcc, attachments, html)
        
        Returns:
            bool: True if sent successfully
        """
        return await self.email_sender.send_email(to, subject, body, **kwargs)
    
    async def reply_to_email_manual(
        self,
        email_id: str,
        reply_body: str
    ) -> bool:
        """
        Manually reply to email
        
        Args:
            email_id: ID of email to reply to
            reply_body: Reply message body
        
        Returns:
            bool: True if sent successfully
        """
        try:
            # Fetch the original email
            emails = await self.email_reader.fetch_emails(limit=100, unread_only=False)
            original_email = next((e for e in emails if e.get('id') == email_id), None)
            
            if not original_email:
                logger.error(f"Email {email_id} not found")
                return False
            
            return await self.email_sender.reply_to_email(original_email, reply_body)
        except Exception as e:
            logger.error(f"Error replying to email: {e}")
            return False
    
    async def get_email_summary_batch(
        self,
        limit: int = 10
    ) -> List[Dict]:
        """
        Get batch of emails with AI summaries
        
        Args:
            limit: Maximum emails to process
        
        Returns:
            List of emails with summaries
        """
        emails = await self.fetch_new_emails(limit=limit, unread_only=False)
        return await self.email_summarizer.summarize_multiple(emails)
    
    async def mark_as_read(self, email_id: str) -> bool:
        """Mark email as read"""
        return await self.email_reader.mark_as_read(email_id)
    
    async def get_folders(self) -> List[str]:
        """Get list of email folders"""
        return await self.email_reader.get_folder_list()
    
    def get_statistics(self) -> Dict[str, any]:
        """Get manager statistics"""
        return {
            'total_emails_processed': self.total_emails_processed,
            'total_notifications_sent': self.total_notifications_sent,
            'last_run_time': self.last_run_time,
            'telegram_configured': self.telegram_bot.is_configured(),
            'sms_configured': self.twilio_sender.is_configured(),
            'desktop_notifications_available': self.desktop_notify.is_available()
        }
    
    async def close(self):
        """Close all connections"""
        await self.email_reader.disconnect()
        logger.info("OrbitCommsManager closed")

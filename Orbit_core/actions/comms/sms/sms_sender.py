"""
Twilio SMS Sender - Asynchronous SMS messaging
"""
import asyncio
from typing import Optional
import logging

try:
    from twilio.rest import Client
    from twilio.base.exceptions import TwilioRestException
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False

logger = logging.getLogger('orbit.comms.sms')


class TwilioSender:
    """
    Asynchronous SMS sender using Twilio
    Requires TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER in settings
    """
    
    def __init__(self, settings):
        """
        Initialize Twilio SMS sender with settings
        
        Args:
            settings: Settings object containing Twilio credentials
        """
        self.settings = settings
        self.account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
        self.auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
        self.from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)
        self.client = None
        
        if not TWILIO_AVAILABLE:
            logger.warning("twilio library not installed. SMS features unavailable.")
            return
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
            logger.info("TwilioSender initialized")
        else:
            logger.warning("Twilio credentials not found in settings")
    
    async def send_sms(
        self,
        to: str,
        message: str,
        from_number: Optional[str] = None
    ) -> bool:
        """
        Send SMS message asynchronously
        
        Args:
            to: Recipient phone number (E.164 format, e.g., +1234567890)
            message: Message text (max 1600 chars)
            from_number: Optional custom from number (uses default if not provided)
        
        Returns:
            bool: True if SMS sent successfully
        """
        if not self.client:
            logger.error("Twilio client not initialized")
            return False
        
        sender = from_number or self.from_number
        if not sender:
            logger.error("No from number provided")
            return False
        
        # Truncate message if too long
        if len(message) > 1600:
            message = message[:1597] + "..."
        
        try:
            # Run Twilio API call in executor (it's synchronous)
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self._send_sms_sync,
                to,
                message,
                sender
            )
            
            if result:
                logger.info(f"SMS sent to {to}")
                return True
            else:
                return False
            
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            return False
    
    def _send_sms_sync(self, to: str, message: str, from_number: str) -> bool:
        """Synchronous SMS sending helper"""
        try:
            message_obj = self.client.messages.create(
                body=message,
                from_=from_number,
                to=to
            )
            return message_obj.sid is not None
        except TwilioRestException as e:
            logger.error(f"Twilio error: {e}")
            return False
    
    async def send_email_alert(
        self,
        to: str,
        email: dict,
        priority: bool = False
    ) -> bool:
        """
        Send email alert via SMS
        
        Args:
            to: Recipient phone number
            email: Email dictionary from EmailReader
            priority: If True, marks as priority
        
        Returns:
            bool: True if sent successfully
        """
        try:
            subject = email.get('subject', 'No subject')
            from_addr = email.get('from', 'Unknown')
            
            # Format SMS (keep it short)
            priority_marker = "🔴 PRIORITY " if priority else ""
            message = f"{priority_marker}New email from {from_addr}: {subject}"
            
            # Truncate if needed
            if len(message) > 160:
                message = message[:157] + "..."
            
            return await self.send_sms(to, message)
            
        except Exception as e:
            logger.error(f"Error sending email alert: {e}")
            return False
    
    async def send_bulk_sms(
        self,
        recipients: list,
        message: str,
        delay_seconds: float = 1.0
    ) -> dict:
        """
        Send same SMS to multiple recipients with delay
        
        Args:
            recipients: List of phone numbers
            message: Message text
            delay_seconds: Delay between sends to avoid rate limiting
        
        Returns:
            Dict mapping recipient to success status
        """
        results = {}
        
        for recipient in recipients:
            success = await self.send_sms(recipient, message)
            results[recipient] = success
            
            # Delay between sends
            if delay_seconds > 0:
                await asyncio.sleep(delay_seconds)
        
        success_count = sum(1 for status in results.values() if status)
        logger.info(f"Bulk SMS complete: {success_count}/{len(recipients)} successful")
        
        return results
    
    def is_configured(self) -> bool:
        """Check if Twilio is properly configured"""
        return self.client is not None and self.from_number is not None

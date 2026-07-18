"""
Telegram Bot Integration - Asynchronous message sending
"""
import asyncio
from typing import Optional
import logging

try:
    from telegram import Bot
    from telegram.error import TelegramError
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False

logger = logging.getLogger('orbit.comms.telegram')


class TelegramBot:
    """
    Asynchronous Telegram bot for sending notifications
    Requires TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in settings
    """
    
    def __init__(self, settings):
        """
        Initialize Telegram bot with settings
        
        Args:
            settings: Settings object containing TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
        """
        self.settings = settings
        self.bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
        self.chat_id = getattr(settings, 'TELEGRAM_CHAT_ID', None)
        self.bot = None
        
        if not TELEGRAM_AVAILABLE:
            logger.warning("python-telegram-bot not installed. Telegram features unavailable.")
            return
        
        if self.bot_token and self.chat_id:
            self.bot = Bot(token=self.bot_token)
            logger.info("TelegramBot initialized")
        else:
            logger.warning("Telegram credentials not found in settings")
    
    async def send_message(
        self,
        message: str,
        chat_id: Optional[str] = None,
        parse_mode: str = 'Markdown'
    ) -> bool:
        """
        Send message via Telegram
        
        Args:
            message: Message text to send
            chat_id: Optional custom chat ID (uses default if not provided)
            parse_mode: Message formatting ('Markdown', 'HTML', or None)
        
        Returns:
            bool: True if message sent successfully
        """
        if not self.bot:
            logger.error("Telegram bot not initialized")
            return False
        
        target_chat_id = chat_id or self.chat_id
        if not target_chat_id:
            logger.error("No chat ID provided")
            return False
        
        try:
            await self.bot.send_message(
                chat_id=target_chat_id,
                text=message,
                parse_mode=parse_mode
            )
            logger.info(f"Telegram message sent to {target_chat_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    async def send_email_notification(
        self,
        email: dict,
        priority: bool = False
    ) -> bool:
        """
        Send formatted email notification via Telegram
        
        Args:
            email: Email dictionary from EmailReader
            priority: If True, marks as priority with emoji
        
        Returns:
            bool: True if sent successfully
        """
        try:
            subject = email.get('subject', 'No subject')
            from_addr = email.get('from', 'Unknown sender')
            body_preview = email.get('body', '')[:200]
            
            # Format message
            priority_marker = "🔴 *PRIORITY*\n" if priority else ""
            message = f"""{priority_marker}📧 *New Email*

*From:* {from_addr}
*Subject:* {subject}

*Preview:*
{body_preview}...
"""
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending email notification: {e}")
            return False
    
    async def send_summary(self, summary: str, title: str = "Email Summary") -> bool:
        """
        Send formatted summary via Telegram
        
        Args:
            summary: Summary text
            title: Summary title
        
        Returns:
            bool: True if sent successfully
        """
        try:
            message = f"""📋 *{title}*

{summary}
"""
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending summary: {e}")
            return False
    
    async def send_action_items(self, action_items: list, email_subject: str = "") -> bool:
        """
        Send formatted action items via Telegram
        
        Args:
            action_items: List of action item strings
            email_subject: Optional email subject for context
        
        Returns:
            bool: True if sent successfully
        """
        try:
            if not action_items:
                return False
            
            header = f"✅ *Action Items*"
            if email_subject:
                header += f"\n_From: {email_subject}_"
            
            message = header + "\n\n"
            for i, item in enumerate(action_items, 1):
                message += f"{i}. {item}\n"
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"Error sending action items: {e}")
            return False
    
    def is_configured(self) -> bool:
        """Check if Telegram is properly configured"""
        return self.bot is not None and self.chat_id is not None

"""
Desktop Notifications - Cross-platform notification system
"""
import logging

try:
    from plyer import notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False

logger = logging.getLogger('orbit.comms.notifications')


class DesktopNotify:
    """
    Cross-platform desktop notification system using plyer
    Works on Windows, macOS, and Linux
    """
    
    def __init__(self, settings):
        """
        Initialize desktop notifier
        
        Args:
            settings: Settings object (not currently used but kept for consistency)
        """
        self.settings = settings
        
        if not PLYER_AVAILABLE:
            logger.warning("plyer library not installed. Desktop notifications unavailable.")
            self.available = False
        else:
            self.available = True
            logger.info("DesktopNotify initialized")
    
    def send_notification(
        self,
        title: str,
        message: str,
        timeout: int = 10,
        app_icon: str = None
    ) -> bool:
        """
        Send desktop notification (synchronous)
        
        Args:
            title: Notification title
            message: Notification message
            timeout: Duration in seconds (default 10)
            app_icon: Optional path to icon file
        
        Returns:
            bool: True if notification sent successfully
        """
        if not self.available:
            logger.error("Desktop notifications not available")
            return False
        
        try:
            notification.notify(
                title=title,
                message=message,
                timeout=timeout,
                app_icon=app_icon
            )
            logger.info(f"Desktop notification sent: {title}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending desktop notification: {e}")
            return False
    
    def notify_new_email(
        self,
        email: dict,
        priority: bool = False
    ) -> bool:
        """
        Send notification for new email
        
        Args:
            email: Email dictionary from EmailReader
            priority: If True, marks as priority
        
        Returns:
            bool: True if sent successfully
        """
        try:
            subject = email.get('subject', 'No subject')
            from_addr = email.get('from', 'Unknown sender')
            
            # Extract just the email address if in "Name <email>" format
            if '<' in from_addr:
                from_addr = from_addr.split('<')[0].strip()
            
            title = "🔴 Priority Email" if priority else "📧 New Email"
            message = f"From: {from_addr}\n{subject}"
            
            # Truncate if too long
            if len(message) > 200:
                message = message[:197] + "..."
            
            timeout = 15 if priority else 10
            return self.send_notification(title, message, timeout)
            
        except Exception as e:
            logger.error(f"Error sending email notification: {e}")
            return False
    
    def notify_summary(
        self,
        summary: str,
        title: str = "Email Summary"
    ) -> bool:
        """
        Send notification with summary
        
        Args:
            summary: Summary text
            title: Notification title
        
        Returns:
            bool: True if sent successfully
        """
        try:
            # Truncate summary for notification
            if len(summary) > 200:
                summary = summary[:197] + "..."
            
            return self.send_notification(title, summary, timeout=12)
            
        except Exception as e:
            logger.error(f"Error sending summary notification: {e}")
            return False
    
    def notify_action_items(
        self,
        action_items: list,
        email_subject: str = ""
    ) -> bool:
        """
        Send notification with action items
        
        Args:
            action_items: List of action item strings
            email_subject: Optional email subject for context
        
        Returns:
            bool: True if sent successfully
        """
        try:
            if not action_items:
                return False
            
            title = "✅ Action Items"
            if email_subject:
                title += f" - {email_subject[:30]}"
            
            # Format action items
            message = f"{len(action_items)} action item(s):\n"
            for i, item in enumerate(action_items[:3], 1):  # Max 3 items
                item_preview = item[:50] + "..." if len(item) > 50 else item
                message += f"{i}. {item_preview}\n"
            
            if len(action_items) > 3:
                message += f"... and {len(action_items) - 3} more"
            
            return self.send_notification(title, message, timeout=15)
            
        except Exception as e:
            logger.error(f"Error sending action items notification: {e}")
            return False
    
    def notify_batch(
        self,
        count: int,
        priority_count: int = 0
    ) -> bool:
        """
        Send batch notification for multiple emails
        
        Args:
            count: Total email count
            priority_count: Number of priority emails
        
        Returns:
            bool: True if sent successfully
        """
        try:
            title = f"📧 {count} New Emails"
            
            if priority_count > 0:
                message = f"{priority_count} priority, {count - priority_count} regular"
            else:
                message = f"{count} new messages in your inbox"
            
            return self.send_notification(title, message, timeout=10)
            
        except Exception as e:
            logger.error(f"Error sending batch notification: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if desktop notifications are available"""
        return self.available

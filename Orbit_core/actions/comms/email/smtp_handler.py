"""
SMTP Email Sender - Asynchronous email sending with templates
"""
import asyncio
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional, Dict
import logging
from pathlib import Path

logger = logging.getLogger('orbit.comms.email.smtp')


class EmailSender:
    """
    Asynchronous SMTP email sender for Orbit
    Handles sending emails, auto-replies, and template management
    """
    
    def __init__(self, settings):
        """
        Initialize SMTP sender with settings
        
        Args:
            settings: Settings object containing EMAIL_ADDRESS, EMAIL_PASSWORD, SMTP_SERVER, SMTP_PORT
        """
        self.settings = settings
        self.email_address = settings.EMAIL_ADDRESS
        self.email_password = settings.EMAIL_PASSWORD
        self.smtp_server = getattr(settings, 'SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = getattr(settings, 'SMTP_PORT', 587)
        
        # Load auto-reply templates
        self.templates = self._load_templates()
        
        logger.info(f"EmailSender initialized for {self.email_address}")
    
    def _load_templates(self) -> Dict[str, str]:
        """Load auto-reply templates from config/templates/"""
        templates = {}
        template_dir = Path(__file__).parent.parent / 'config' / 'templates'
        
        if template_dir.exists():
            for template_file in template_dir.glob('*.txt'):
                template_name = template_file.stem
                try:
                    templates[template_name] = template_file.read_text(encoding='utf-8')
                    logger.info(f"Loaded template: {template_name}")
                except Exception as e:
                    logger.error(f"Error loading template {template_name}: {e}")
        
        return templates
    
    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None,
        html: bool = False
    ) -> bool:
        """
        Send email asynchronously
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body text
            cc: List of CC recipients
            bcc: List of BCC recipients
            attachments: List of file paths to attach
            html: If True, body is HTML content
        
        Returns:
            bool: True if email sent successfully
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to
            msg['Subject'] = subject
            
            if cc:
                msg['Cc'] = ', '.join(cc)
            if bcc:
                msg['Bcc'] = ', '.join(bcc)
            
            # Attach body
            msg_type = 'html' if html else 'plain'
            msg.attach(MIMEText(body, msg_type))
            
            # Attach files
            if attachments:
                for file_path in attachments:
                    await self._attach_file(msg, file_path)
            
            # Send email
            await self._send_message(msg, to, cc, bcc)
            
            logger.info(f"Email sent to {to}: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email to {to}: {e}")
            return False
    
    async def _attach_file(self, msg: MIMEMultipart, file_path: str):
        """Attach file to email message"""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                logger.warning(f"Attachment not found: {file_path}")
                return
            
            # Read file asynchronously
            loop = asyncio.get_event_loop()
            file_data = await loop.run_in_executor(
                None,
                file_path.read_bytes
            )
            
            # Create MIME attachment
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(file_data)
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename={file_path.name}'
            )
            
            msg.attach(part)
            logger.info(f"Attached file: {file_path.name}")
            
        except Exception as e:
            logger.error(f"Error attaching file {file_path}: {e}")
    
    async def _send_message(
        self,
        msg: MIMEMultipart,
        to: str,
        cc: Optional[List[str]],
        bcc: Optional[List[str]]
    ):
        """Send MIME message via SMTP"""
        # Build recipient list
        recipients = [to]
        if cc:
            recipients.extend(cc)
        if bcc:
            recipients.extend(bcc)
        
        # Send via aiosmtplib
        await aiosmtplib.send(
            msg,
            hostname=self.smtp_server,
            port=self.smtp_port,
            username=self.email_address,
            password=self.email_password,
            start_tls=True
        )
    
    async def send_auto_reply(
        self,
        to: str,
        template_name: str = 'out_of_office',
        custom_vars: Optional[Dict[str, str]] = None
    ) -> bool:
        """
        Send auto-reply using template
        
        Args:
            to: Recipient email address
            template_name: Name of template to use (without .txt extension)
            custom_vars: Dictionary of variables to replace in template
        
        Returns:
            bool: True if sent successfully
        """
        try:
            # Get template
            if template_name not in self.templates:
                logger.error(f"Template not found: {template_name}")
                return False
            
            template_body = self.templates[template_name]
            
            # Replace variables
            if custom_vars:
                for key, value in custom_vars.items():
                    template_body = template_body.replace(f'{{{key}}}', value)
            
            # Send email
            subject = f"Auto-reply: {template_name.replace('_', ' ').title()}"
            return await self.send_email(
                to=to,
                subject=subject,
                body=template_body
            )
            
        except Exception as e:
            logger.error(f"Error sending auto-reply to {to}: {e}")
            return False
    
    async def send_bulk_emails(
        self,
        recipients: List[str],
        subject: str,
        body: str,
        delay_seconds: float = 1.0
    ) -> Dict[str, bool]:
        """
        Send same email to multiple recipients with delay
        
        Args:
            recipients: List of recipient email addresses
            subject: Email subject
            body: Email body
            delay_seconds: Delay between sends to avoid rate limiting
        
        Returns:
            Dict mapping recipient to success status
        """
        results = {}
        
        for recipient in recipients:
            success = await self.send_email(recipient, subject, body)
            results[recipient] = success
            
            # Delay between sends
            if delay_seconds > 0:
                await asyncio.sleep(delay_seconds)
        
        success_count = sum(1 for status in results.values() if status)
        logger.info(f"Bulk send complete: {success_count}/{len(recipients)} successful")
        
        return results
    
    def add_template(self, name: str, content: str):
        """
        Add new auto-reply template
        
        Args:
            name: Template name
            content: Template content (use {variable} for placeholders)
        """
        self.templates[name] = content
        logger.info(f"Added template: {name}")
    
    def get_templates(self) -> Dict[str, str]:
        """Get all available templates"""
        return self.templates.copy()
    
    async def reply_to_email(
        self,
        original_email: Dict,
        reply_body: str
    ) -> bool:
        """
        Reply to an email
        
        Args:
            original_email: Original email dict (from EmailReader)
            reply_body: Reply message body
        
        Returns:
            bool: True if sent successfully
        """
        try:
            # Extract sender from original
            to_addr = original_email.get('from', '')
            if '<' in to_addr:
                # Extract email from "Name <email@domain.com>" format
                to_addr = to_addr.split('<')[1].split('>')[0]
            
            # Create reply subject
            original_subject = original_email.get('subject', '')
            if not original_subject.lower().startswith('re:'):
                reply_subject = f"Re: {original_subject}"
            else:
                reply_subject = original_subject
            
            # Send reply
            return await self.send_email(
                to=to_addr,
                subject=reply_subject,
                body=reply_body
            )
            
        except Exception as e:
            logger.error(f"Error replying to email: {e}")
            return False

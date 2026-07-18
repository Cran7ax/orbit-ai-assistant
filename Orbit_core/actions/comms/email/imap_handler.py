"""
IMAP Email Reader - Asynchronous email fetching and management
"""
import asyncio
import imaplib
import email
from email.header import decode_header
from typing import List, Dict, Optional
import logging
from datetime import datetime

logger = logging.getLogger('orbit.comms.email.imap')


class EmailReader:
    """
    Asynchronous IMAP email reader for Orbit
    Reads, fetches, and marks emails using IMAP protocol
    """
    
    def __init__(self, settings):
        """
        Initialize IMAP reader with settings
        
        Args:
            settings: Settings object containing EMAIL_ADDRESS, EMAIL_PASSWORD, IMAP_SERVER, IMAP_PORT
        """
        self.settings = settings
        self.email_address = settings.EMAIL_ADDRESS
        self.email_password = settings.EMAIL_PASSWORD
        self.imap_server = getattr(settings, 'IMAP_SERVER', 'imap.gmail.com')
        self.imap_port = getattr(settings, 'IMAP_PORT', 993)
        self.connection = None
        
        logger.info(f"EmailReader initialized for {self.email_address}")
    
    async def connect(self) -> bool:
        """
        Establish IMAP connection asynchronously
        
        Returns:
            bool: True if connection successful
        """
        try:
            # Run IMAP connection in thread pool (IMAP is sync-only)
            loop = asyncio.get_event_loop()
            self.connection = await loop.run_in_executor(
                None,
                self._sync_connect
            )
            logger.info("IMAP connection established")
            return True
        except Exception as e:
            logger.error(f"IMAP connection failed: {e}")
            return False
    
    def _sync_connect(self):
        """Synchronous IMAP connection helper"""
        mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
        mail.login(self.email_address, self.email_password)
        return mail
    
    async def disconnect(self):
        """Close IMAP connection"""
        if self.connection:
            try:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, self.connection.logout)
                logger.info("IMAP connection closed")
            except Exception as e:
                logger.error(f"Error closing IMAP connection: {e}")
    
    async def fetch_emails(
        self,
        folder: str = 'INBOX',
        unread_only: bool = True,
        limit: int = 20
    ) -> List[Dict]:
        """
        Fetch emails from specified folder
        
        Args:
            folder: IMAP folder name (default: INBOX)
            unread_only: Only fetch unread emails
            limit: Maximum number of emails to fetch
        
        Returns:
            List of email dictionaries with keys: id, from, subject, date, body, has_attachments
        """
        if not self.connection:
            await self.connect()
        
        try:
            loop = asyncio.get_event_loop()
            emails = await loop.run_in_executor(
                None,
                self._sync_fetch_emails,
                folder,
                unread_only,
                limit
            )
            logger.info(f"Fetched {len(emails)} emails from {folder}")
            return emails
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []
    
    def _sync_fetch_emails(self, folder: str, unread_only: bool, limit: int) -> List[Dict]:
        """Synchronous email fetching helper"""
        self.connection.select(folder)
        
        # Search for emails
        search_criteria = 'UNSEEN' if unread_only else 'ALL'
        status, message_ids = self.connection.search(None, search_criteria)
        
        if status != 'OK':
            return []
        
        # Get list of email IDs
        email_ids = message_ids[0].split()
        email_ids = email_ids[-limit:] if len(email_ids) > limit else email_ids
        
        emails = []
        for email_id in reversed(email_ids):  # Most recent first
            try:
                # Fetch email data
                status, msg_data = self.connection.fetch(email_id, '(RFC822)')
                if status != 'OK':
                    continue
                
                # Parse email
                raw_email = msg_data[0][1]
                email_message = email.message_from_bytes(raw_email)
                
                # Extract email details
                email_dict = self._parse_email(email_id.decode(), email_message)
                emails.append(email_dict)
                
            except Exception as e:
                logger.error(f"Error parsing email {email_id}: {e}")
                continue
        
        return emails
    
    def _parse_email(self, email_id: str, email_message) -> Dict:
        """
        Parse email message into dictionary
        
        Args:
            email_id: Email ID string
            email_message: email.message.Message object
        
        Returns:
            Dict with email details
        """
        # Decode subject
        subject = self._decode_header(email_message.get('Subject', ''))
        
        # Get sender
        from_addr = self._decode_header(email_message.get('From', ''))
        
        # Get date
        date_str = email_message.get('Date', '')
        try:
            date = email.utils.parsedate_to_datetime(date_str)
        except:
            date = datetime.now()
        
        # Extract body
        body = self._extract_body(email_message)
        
        # Check for attachments
        has_attachments = any(part.get_content_disposition() == 'attachment' 
                             for part in email_message.walk())
        
        return {
            'id': email_id,
            'from': from_addr,
            'subject': subject,
            'date': date.isoformat() if hasattr(date, 'isoformat') else str(date),
            'body': body,
            'has_attachments': has_attachments,
            'raw_message': email_message  # Store for later use
        }
    
    def _decode_header(self, header: str) -> str:
        """Decode email header"""
        if not header:
            return ''
        
        decoded_parts = decode_header(header)
        decoded_str = ''
        
        for content, encoding in decoded_parts:
            if isinstance(content, bytes):
                decoded_str += content.decode(encoding or 'utf-8', errors='ignore')
            else:
                decoded_str += str(content)
        
        return decoded_str
    
    def _extract_body(self, email_message) -> str:
        """Extract email body text"""
        body = ''
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type()
                content_disposition = part.get_content_disposition()
                
                if content_type == 'text/plain' and content_disposition != 'attachment':
                    try:
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
                    except:
                        continue
        else:
            try:
                body = email_message.get_payload(decode=True).decode('utf-8', errors='ignore')
            except:
                body = str(email_message.get_payload())
        
        return body.strip()
    
    async def mark_as_read(self, email_id: str, folder: str = 'INBOX') -> bool:
        """
        Mark email as read
        
        Args:
            email_id: Email ID to mark
            folder: IMAP folder name
        
        Returns:
            bool: True if successful
        """
        if not self.connection:
            await self.connect()
        
        try:
            loop = asyncio.get_event_loop()
            success = await loop.run_in_executor(
                None,
                self._sync_mark_as_read,
                email_id,
                folder
            )
            logger.info(f"Marked email {email_id} as read")
            return success
        except Exception as e:
            logger.error(f"Error marking email as read: {e}")
            return False
    
    def _sync_mark_as_read(self, email_id: str, folder: str) -> bool:
        """Synchronous mark as read helper"""
        self.connection.select(folder)
        self.connection.store(email_id.encode(), '+FLAGS', '\\Seen')
        return True
    
    async def get_folder_list(self) -> List[str]:
        """
        Get list of available IMAP folders
        
        Returns:
            List of folder names
        """
        if not self.connection:
            await self.connect()
        
        try:
            loop = asyncio.get_event_loop()
            folders = await loop.run_in_executor(None, self._sync_get_folders)
            logger.info(f"Found {len(folders)} folders")
            return folders
        except Exception as e:
            logger.error(f"Error getting folder list: {e}")
            return []
    
    def _sync_get_folders(self) -> List[str]:
        """Synchronous folder list helper"""
        status, folders = self.connection.list()
        if status != 'OK':
            return []
        
        folder_names = []
        for folder in folders:
            # Parse folder name from response
            parts = folder.decode().split('"')
            if len(parts) >= 3:
                folder_names.append(parts[-2])
        
        return folder_names

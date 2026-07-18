"""Email handling module - IMAP, SMTP, filtering, and summarization"""

from .imap_handler import EmailReader
from .smtp_handler import EmailSender
from .filters import EmailFilter
from .summarizer import EmailSummarizer

__all__ = ['EmailReader', 'EmailSender', 'EmailFilter', 'EmailSummarizer']

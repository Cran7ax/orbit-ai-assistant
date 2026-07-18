"""
AI-Powered Email Summarizer - Uses LLMRouter for intelligent summarization
"""
from typing import List, Dict, Optional
import logging

logger = logging.getLogger('orbit.comms.email.summarizer')


class EmailSummarizer:
    """
    AI-powered email summarization and action item extraction
    Integrates with Orbit's LLMRouter for intelligent email processing
    """
    
    def __init__(self, settings, llm_router):
        """
        Initialize email summarizer with LLMRouter
        
        Args:
            settings: Settings object
            llm_router: LLMRouter instance for AI generation
        """
        self.settings = settings
        self.llm_router = llm_router
        
        logger.info("EmailSummarizer initialized with LLMRouter")
    
    async def summarize_email(self, email: Dict, max_length: int = 150) -> str:
        """
        Generate AI summary of single email
        
        Args:
            email: Email dictionary from EmailReader
            max_length: Maximum summary length in words
        
        Returns:
            str: AI-generated summary
        """
        try:
            subject = email.get('subject', 'No subject')
            body = email.get('body', '')
            from_addr = email.get('from', 'Unknown sender')
            
            # Create prompt for LLM
            prompt = f"""Summarize this email in {max_length} words or less:

From: {from_addr}
Subject: {subject}

Body:
{body[:2000]}

Provide a concise summary focusing on key points and any action items."""

            # Generate summary using LLMRouter
            summary = ''
            for chunk in self.llm_router.generate(prompt, context=[]):
                summary += chunk
            
            # Clean up summary
            summary = summary.strip()
            
            logger.info(f"Generated summary for email: {subject}")
            return summary
            
        except Exception as e:
            logger.error(f"Error summarizing email: {e}")
            # Fallback to basic summary
            return self._basic_summary(email)
    
    def _basic_summary(self, email: Dict) -> str:
        """Fallback basic summary without AI"""
        subject = email.get('subject', 'No subject')
        body = email.get('body', '')
        from_addr = email.get('from', 'Unknown')
        
        # Extract first sentence or 100 chars of body
        body_preview = body[:100].split('.')[0] if body else 'No content'
        
        return f"From {from_addr}: {subject}. {body_preview}..."
    
    async def summarize_multiple(self, emails: List[Dict]) -> List[Dict]:
        """
        Summarize multiple emails
        
        Args:
            emails: List of email dictionaries
        
        Returns:
            List of emails with added 'summary' field
        """
        summarized_emails = []
        
        for email in emails:
            summary = await self.summarize_email(email)
            email_with_summary = email.copy()
            email_with_summary['summary'] = summary
            summarized_emails.append(email_with_summary)
        
        logger.info(f"Summarized {len(emails)} emails")
        return summarized_emails
    
    async def extract_action_items(self, email: Dict) -> List[str]:
        """
        Extract action items from email using AI
        
        Args:
            email: Email dictionary from EmailReader
        
        Returns:
            List of action items (strings)
        """
        try:
            subject = email.get('subject', 'No subject')
            body = email.get('body', '')
            
            # Create prompt for action item extraction
            prompt = f"""Analyze this email and extract any action items or tasks that need to be done:

Subject: {subject}

Body:
{body[:2000]}

List each action item as a separate bullet point. If there are no action items, respond with "No action items found."
Format: - Action item text"""

            # Generate action items using LLMRouter
            response = ''
            for chunk in self.llm_router.generate(prompt, context=[]):
                response += chunk
            
            # Parse action items from response
            action_items = self._parse_action_items(response)
            
            logger.info(f"Extracted {len(action_items)} action items from: {subject}")
            return action_items
            
        except Exception as e:
            logger.error(f"Error extracting action items: {e}")
            return []
    
    def _parse_action_items(self, response: str) -> List[str]:
        """Parse action items from LLM response"""
        action_items = []
        
        # Check if no action items
        if 'no action items' in response.lower():
            return []
        
        # Split by lines and extract bullet points
        for line in response.split('\n'):
            line = line.strip()
            # Match bullet points: "- Item", "* Item", "• Item", or numbered "1. Item"
            if line.startswith(('-', '*', '•')) or (len(line) > 2 and line[0].isdigit() and line[1] in '.)'):
                # Remove bullet/number prefix
                item = line.lstrip('-*•0123456789.) ').strip()
                if item:
                    action_items.append(item)
        
        return action_items
    
    async def summarize_conversation(self, emails: List[Dict]) -> str:
        """
        Summarize an entire email conversation thread
        
        Args:
            emails: List of emails in the conversation (chronological order)
        
        Returns:
            str: Summary of the conversation
        """
        try:
            if not emails:
                return "No emails in conversation"
            
            # Build conversation context
            conversation_text = ""
            for i, email in enumerate(emails, 1):
                from_addr = email.get('from', 'Unknown')
                subject = email.get('subject', 'No subject')
                body = email.get('body', '')[:500]  # First 500 chars
                
                conversation_text += f"\nEmail {i}:\nFrom: {from_addr}\nSubject: {subject}\n{body}\n"
            
            # Create summarization prompt
            prompt = f"""Summarize this email conversation thread. Focus on:
1. Main topic/issue being discussed
2. Key decisions made
3. Outstanding questions or action items

Conversation:
{conversation_text[:3000]}

Provide a concise summary (max 200 words)."""

            # Generate summary
            summary = ''
            for chunk in self.llm_router.generate(prompt, context=[]):
                summary += chunk
            
            logger.info(f"Generated conversation summary for {len(emails)} emails")
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Error summarizing conversation: {e}")
            return f"Conversation with {len(emails)} emails (summary unavailable)"
    
    async def generate_reply_suggestion(
        self,
        email: Dict,
        tone: str = 'professional'
    ) -> str:
        """
        Generate AI-powered reply suggestion
        
        Args:
            email: Original email dictionary
            tone: Reply tone ('professional', 'casual', 'friendly')
        
        Returns:
            str: Suggested reply text
        """
        try:
            subject = email.get('subject', 'No subject')
            body = email.get('body', '')
            from_addr = email.get('from', 'Unknown sender')
            
            # Create prompt for reply generation
            prompt = f"""Generate a {tone} reply to this email:

From: {from_addr}
Subject: {subject}

Body:
{body[:1500]}

Write a {tone} response that addresses the main points. Keep it concise (max 150 words)."""

            # Generate reply using LLMRouter
            reply = ''
            for chunk in self.llm_router.generate(prompt, context=[]):
                reply += chunk
            
            logger.info(f"Generated {tone} reply suggestion for: {subject}")
            return reply.strip()
            
        except Exception as e:
            logger.error(f"Error generating reply suggestion: {e}")
            return ""
    
    async def classify_email(self, email: Dict) -> Dict[str, any]:
        """
        Classify email by category, sentiment, and urgency using AI
        
        Args:
            email: Email dictionary
        
        Returns:
            Dict with classification results
        """
        try:
            subject = email.get('subject', 'No subject')
            body = email.get('body', '')[:1000]
            
            prompt = f"""Classify this email:

Subject: {subject}
Body: {body}

Provide classification in this format:
Category: [work/personal/marketing/notification/other]
Sentiment: [positive/neutral/negative]
Urgency: [high/medium/low]
Requires Reply: [yes/no]"""

            # Generate classification
            response = ''
            for chunk in self.llm_router.generate(prompt, context=[]):
                response += chunk
            
            # Parse classification
            classification = self._parse_classification(response)
            
            logger.info(f"Classified email: {subject}")
            return classification
            
        except Exception as e:
            logger.error(f"Error classifying email: {e}")
            return {
                'category': 'unknown',
                'sentiment': 'neutral',
                'urgency': 'medium',
                'requires_reply': False
            }
    
    def _parse_classification(self, response: str) -> Dict[str, any]:
        """Parse classification from LLM response"""
        classification = {
            'category': 'unknown',
            'sentiment': 'neutral',
            'urgency': 'medium',
            'requires_reply': False
        }
        
        response_lower = response.lower()
        
        # Extract category
        for category in ['work', 'personal', 'marketing', 'notification']:
            if category in response_lower:
                classification['category'] = category
                break
        
        # Extract sentiment
        for sentiment in ['positive', 'negative', 'neutral']:
            if sentiment in response_lower:
                classification['sentiment'] = sentiment
                break
        
        # Extract urgency
        for urgency in ['high', 'low', 'medium']:
            if urgency in response_lower:
                classification['urgency'] = urgency
                break
        
        # Extract reply requirement
        if 'requires reply: yes' in response_lower or 'reply: yes' in response_lower:
            classification['requires_reply'] = True
        
        return classification

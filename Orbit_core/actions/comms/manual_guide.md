# 📘 Orbit Communications System - Manual Guide

## Phase 2 Upgrade - Asynchronous Communication Module

**Generated:** November 4, 2025  
**Version:** 2.0.0  
**Architecture:** Asynchronous (async/await)  
**AI Integration:** LLMRouter (gpt-4o-mini)

---

## 🎯 Overview

The Orbit Communications System is a comprehensive, asynchronous communication automation platform that handles:

- **Email Operations** (IMAP reading, SMTP sending)
- **AI-Powered Summarization** (via LLMRouter)
- **Priority Filtering** (keyword and sender-based)
- **Multi-Channel Notifications** (Desktop, Telegram, SMS)
- **Rule-Based Automation** (YAML configuration)
- **Scheduled Processing** (APScheduler integration)

### Key Features

✅ **13 Core Features Implemented:**
1. Read Emails (IMAP, async)
2. Send Emails (SMTP, async)
3. Priority Email Filtering
4. AI Email Summarization
5. AI Action Item Extraction
6. Telegram Integration
7. SMS via Twilio
8. Desktop Notifications
9. Conversation Summarization
10. Rules Engine (YAML)
11. Mark Emails as Read
12. Auto-Reply Templates
13. Scheduled Processing

---

## 📁 Architecture

```
Orbit_core/actions/comms/
├── __init__.py                    # Main module exports
├── manager.py                      # OrbitCommsManager (orchestrator)
├── scheduler.py                    # CommsScheduler (APScheduler)
├── rules_engine.py                 # RulesEngine (YAML-based)
│
├── email/
│   ├── __init__.py
│   ├── imap_handler.py            # EmailReader (async IMAP)
│   ├── smtp_handler.py            # EmailSender (async SMTP)
│   ├── filters.py                 # EmailFilter (priority/spam)
│   └── summarizer.py              # EmailSummarizer (AI-powered)
│
├── telegram/
│   ├── __init__.py
│   └── telegram_bot.py            # TelegramBot (async messaging)
│
├── sms/
│   ├── __init__.py
│   └── sms_sender.py              # TwilioSender (async SMS)
│
├── notifications/
│   ├── __init__.py
│   └── desktop_notify.py          # DesktopNotify (plyer)
│
└── config/
    ├── rules.yaml                 # Rule definitions
    └── templates/
        ├── out_of_office.txt      # Auto-reply templates
        ├── acknowledgment.txt
        └── in_meeting.txt
```

---

## 🔧 Installation & Dependencies

### Required Packages

Add these to `requirements.txt`:

```txt
# Existing
twilio>=9.0.0
plyer>=2.1.0

# NEW - Phase 2 Upgrade
aiosmtplib>=2.0.0
python-telegram-bot>=20.0
APScheduler>=3.10.0
PyYAML>=6.0
```

### Install Command

```bash
pip install aiosmtplib python-telegram-bot APScheduler PyYAML
```

---

## ⚙️ Configuration

### Environment Variables (in Settings)

The system reads these from your **existing** `Settings` object:

```python
# Email (Required)
EMAIL_ADDRESS = "your@email.com"
EMAIL_PASSWORD = "your_app_password"
IMAP_SERVER = "imap.gmail.com"  # Default
IMAP_PORT = 993  # Default
SMTP_SERVER = "smtp.gmail.com"  # Default
SMTP_PORT = 587  # Default

# Telegram (Optional)
TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "your_chat_id"

# Twilio SMS (Optional)
TWILIO_ACCOUNT_SID = "your_account_sid"
TWILIO_AUTH_TOKEN = "your_auth_token"
TWILIO_PHONE_NUMBER = "+1234567890"

# SMS Alerts (Optional)
ALERT_PHONE_NUMBER = "+1234567890"  # For rule-based SMS alerts
```

### Gmail App Password Setup

1. Enable 2-Step Verification: https://myaccount.google.com/security
2. Enable IMAP: https://mail.google.com/mail/u/0/#settings/fwdandpop
3. Generate App Password: https://myaccount.google.com/apppasswords
4. Use the 16-character password as `EMAIL_PASSWORD`

---

## 🚀 Quick Start

### Basic Setup (Manual Testing)

```python
import asyncio
from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter
from Orbit_core.actions.comms import OrbitCommsManager

# Initialize
settings = Settings()
llm_router = LLMRouter(settings)
manager = OrbitCommsManager(settings, llm_router)

# Run single cycle
async def test():
    results = await manager.run_cycle(
        unread_only=True,
        limit=10,
        notify=True
    )
    print(f"Results: {results}")
    await manager.close()

# Execute
asyncio.run(test())
```

### With Scheduler (Automatic Polling)

```python
import asyncio
from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter
from Orbit_core.actions.comms import CommsScheduler
from Orbit_core.actions.comms.scheduler import create_scheduler

# Quick setup function
scheduler = create_scheduler(
    settings=Settings(),
    llm_router=LLMRouter(Settings()),
    memory_store=None,  # Optional
    interval_minutes=5,
    auto_start=True
)

# Keep running
try:
    asyncio.get_event_loop().run_forever()
except KeyboardInterrupt:
    scheduler.stop()
```

---

## 📚 Manual Testing Guide

### 1. Fetch Emails

```python
import asyncio
from Orbit_core.actions.comms.email import EmailReader
from Orbit_core.config.settings import Settings

async def test_fetch():
    reader = EmailReader(Settings())
    
    # Fetch unread emails
    emails = await reader.fetch_emails(
        folder='INBOX',
        unread_only=True,
        limit=10
    )
    
    print(f"Fetched {len(emails)} emails:")
    for email in emails:
        print(f"  - From: {email['from']}")
        print(f"    Subject: {email['subject']}")
        print(f"    Date: {email['date']}")
        print()
    
    await reader.disconnect()

asyncio.run(test_fetch())
```

### 2. Send Email

```python
import asyncio
from Orbit_core.actions.comms.email import EmailSender
from Orbit_core.config.settings import Settings

async def test_send():
    sender = EmailSender(Settings())
    
    success = await sender.send_email(
        to="recipient@example.com",
        subject="Test Email from Orbit",
        body="This is a test email sent via the new async system."
    )
    
    print(f"Email sent: {success}")

asyncio.run(test_send())
```

### 3. Filter Priority Emails

```python
from Orbit_core.actions.comms.email import EmailFilter
from Orbit_core.config.settings import Settings

# Create filter
filter = EmailFilter(Settings())

# Add VIP senders
filter.add_vip_sender("boss@company.com")
filter.add_vip_sender("client@important.com")

# Test with emails
emails = [...]  # Your email list
priority_emails = filter.filter_priority_emails(emails)
print(f"Found {len(priority_emails)} priority emails")
```

### 4. AI Email Summarization

```python
import asyncio
from Orbit_core.actions.comms.email import EmailSummarizer
from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter

async def test_summarize():
    settings = Settings()
    llm = LLMRouter(settings)
    summarizer = EmailSummarizer(settings, llm)
    
    # Example email
    email = {
        'subject': 'Q4 Project Status',
        'from': 'john@company.com',
        'body': 'Long email content here...'
    }
    
    # Generate summary
    summary = await summarizer.summarize_email(email)
    print(f"Summary: {summary}")
    
    # Extract action items
    action_items = await summarizer.extract_action_items(email)
    print(f"Action Items: {action_items}")

asyncio.run(test_summarize())
```

### 5. Send Telegram Notification

```python
import asyncio
from Orbit_core.actions.comms.telegram import TelegramBot
from Orbit_core.config.settings import Settings

async def test_telegram():
    bot = TelegramBot(Settings())
    
    if bot.is_configured():
        success = await bot.send_message("Test message from Orbit Comms!")
        print(f"Telegram sent: {success}")
    else:
        print("Telegram not configured")

asyncio.run(test_telegram())
```

### 6. Send SMS Alert

```python
import asyncio
from Orbit_core.actions.comms.sms import TwilioSender
from Orbit_core.config.settings import Settings

async def test_sms():
    sms = TwilioSender(Settings())
    
    if sms.is_configured():
        success = await sms.send_sms(
            to="+1234567890",
            message="Test SMS from Orbit!"
        )
        print(f"SMS sent: {success}")
    else:
        print("Twilio not configured")

asyncio.run(test_sms())
```

### 7. Desktop Notification

```python
from Orbit_core.actions.comms.notifications import DesktopNotify
from Orbit_core.config.settings import Settings

# Desktop notifications are synchronous
notify = DesktopNotify(Settings())

if notify.is_available():
    notify.send_notification(
        title="Test Notification",
        message="This is a test from Orbit Comms",
        timeout=10
    )
else:
    print("Desktop notifications not available")
```

### 8. Rules Engine

```python
from Orbit_core.actions.comms.rules_engine import RulesEngine
from Orbit_core.config.settings import Settings

# Initialize
rules = RulesEngine(Settings())

# Test email against rules
email = {
    'subject': 'URGENT: Project Deadline',
    'from': 'boss@company.com',
    'body': 'We need this done ASAP...'
}

# Evaluate
matching_rules = rules.evaluate_email(email)
print(f"Matched {len(matching_rules)} rules")

# Get actions
actions = rules.get_actions(matching_rules)
print(f"Actions: {actions}")
```

### 9. Full Cycle Test

```python
import asyncio
from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter
from Orbit_core.actions.comms import OrbitCommsManager

async def full_cycle_test():
    settings = Settings()
    llm = LLMRouter(settings)
    manager = OrbitCommsManager(settings, llm)
    
    print("Running full communication cycle...")
    
    results = await manager.run_cycle(
        unread_only=True,
        limit=20,
        notify=True
    )
    
    print("\nCycle Results:")
    print(f"  Emails Fetched: {results['emails_fetched']}")
    print(f"  Priority Emails: {results['priority_emails']}")
    print(f"  Notifications Sent: {results['notifications_sent']}")
    print(f"  Errors: {results['errors']}")
    
    # Get statistics
    stats = manager.get_statistics()
    print("\nManager Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    await manager.close()

asyncio.run(full_cycle_test())
```

---

## 🔌 Integration with Orbit

### Step-by-Step Integration

#### 1. Import in `source_selector.py`

```python
# At top of Orbit_core/intent/source_selector.py
from Orbit_core.actions.comms import OrbitCommsManager
```

#### 2. Initialize in `__init__` method

```python
class SourceSelector:
    def __init__(self, llm_router, settings):
        self.llm = llm_router
        self.settings = settings
        
        # ... existing initializations ...
        
        # Phase 2 Upgrade: Communications Manager
        self.comms_manager = OrbitCommsManager(settings, llm_router)
```

#### 3. Add Intent Classification

```python
def classify_intent(self, query: str) -> str:
    query_lower = query.lower().strip()
    
    # ... existing classifications ...
    
    # Communication features (Phase 2 Upgrade)
    comms_keywords = [
        'check email', 'read email', 'new email', 'unread email',
        'send email to', 'compose email', 'reply to email',
        'email summary', 'summarize email', 'email status',
        'priority email', 'urgent email'
    ]
    if any(keyword in query_lower for keyword in comms_keywords):
        return 'communications'
    
    # ... rest of classifications ...
```

#### 4. Add Handler Method

```python
async def _handle_communications(self, query: str) -> str:
    """Handle communication requests via new async system"""
    query_lower = query.lower()
    
    try:
        # Check emails
        if any(word in query_lower for word in ['check', 'read', 'show', 'get']):
            emails = await self.comms_manager.fetch_new_emails(limit=10)
            
            if not emails:
                return "You have no new emails."
            
            # Build response
            response = f"You have {len(emails)} new email(s):\n\n"
            for i, email in enumerate(emails[:5], 1):
                response += f"{i}. From: {email['from']}\n"
                response += f"   Subject: {email['subject']}\n\n"
            
            return response
        
        # Priority emails
        elif 'priority' in query_lower or 'urgent' in query_lower:
            emails = await self.comms_manager.fetch_new_emails(limit=20)
            priority = self.comms_manager.email_filter.filter_priority_emails(emails)
            
            if not priority:
                return "No priority emails found."
            
            response = f"You have {len(priority)} priority email(s):\n\n"
            for i, email in enumerate(priority[:5], 1):
                response += f"{i}. From: {email['from']}\n"
                response += f"   Subject: {email['subject']}\n\n"
            
            return response
        
        # Email summary
        elif 'summary' in query_lower or 'summarize' in query_lower:
            emails = await self.comms_manager.get_email_summary_batch(limit=5)
            
            if not emails:
                return "No emails to summarize."
            
            response = "Email Summaries:\n\n"
            for i, email in enumerate(emails, 1):
                response += f"{i}. {email['subject']}\n"
                response += f"   {email.get('summary', 'No summary available')}\n\n"
            
            return response
        
        # Send email
        elif 'send email' in query_lower or 'compose' in query_lower:
            # This would need more sophisticated parsing
            return "To send an email, please provide: recipient, subject, and message."
        
        else:
            return "Email command not recognized. Try 'check emails' or 'show priority emails'."
    
    except Exception as e:
        return f"Error with email system: {str(e)}"
```

#### 5. Update `process()` method

```python
def process(self, query: str, context: List[Dict] = None):
    """Process query - make it async-compatible"""
    # ... existing code ...
    
    intent = self.classify_intent(query)
    
    try:
        if intent == 'communications':
            # Run async handler
            yield asyncio.run(self._handle_communications(query))
        elif intent == 'weather':
            yield self._handle_weather(query)
        # ... other intents ...
    except Exception as e:
        yield f"Error: {str(e)}"
```

---

## 📝 Customization

### Add Custom Rules

Edit `Orbit_core/actions/comms/config/rules.yaml`:

```yaml
rules:
  - name: "My Custom Rule"
    enabled: true
    conditions:
      from_contains:
        - "important@example.com"
      subject_keywords:
        - "contract"
        - "agreement"
      has_attachments: true
    actions:
      mark_priority: true
      desktop_notification: true
      telegram_notification: true
      sms_alert: false
      auto_reply: false
      forward_to:
        - "backup@company.com"
```

### Add Custom Templates

Create new template file in `config/templates/`:

```txt
# my_template.txt
Hello,

Thank you for your message regarding {topic}.

I will {action} and get back to you by {deadline}.

Best regards,
{sender_name}
```

Use it:

```python
await email_sender.send_auto_reply(
    to="someone@example.com",
    template_name="my_template",
    custom_vars={
        'topic': 'the project',
        'action': 'review the documents',
        'deadline': 'Friday',
        'sender_name': 'John Doe'
    }
)
```

---

## 🐛 Troubleshooting

### Email Connection Issues

```python
# Test IMAP connection
import asyncio
from Orbit_core.actions.comms.email import EmailReader
from Orbit_core.config.settings import Settings

async def test_connection():
    reader = EmailReader(Settings())
    success = await reader.connect()
    print(f"Connection successful: {success}")
    await reader.disconnect()

asyncio.run(test_connection())
```

### Telegram Not Working

```python
from Orbit_core.actions.comms.telegram import TelegramBot
from Orbit_core.config.settings import Settings

bot = TelegramBot(Settings())
print(f"Telegram configured: {bot.is_configured()}")
print(f"Bot token: {bot.bot_token[:10]}..." if bot.bot_token else "None")
print(f"Chat ID: {bot.chat_id}")
```

### Check System Status

```python
import asyncio
from Orbit_core.actions.comms import OrbitCommsManager
from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter

async def system_status():
    manager = OrbitCommsManager(Settings(), LLMRouter(Settings()))
    stats = manager.get_statistics()
    
    print("System Status:")
    print(f"  Telegram: {'✅' if stats['telegram_configured'] else '❌'}")
    print(f"  SMS: {'✅' if stats['sms_configured'] else '❌'}")
    print(f"  Desktop: {'✅' if stats['desktop_notifications_available'] else '❌'}")

asyncio.run(system_status())
```

---

## 📊 Performance Notes

- **Async Operations:** All I/O operations (IMAP, SMTP, Telegram, SMS) run asynchronously
- **Email Fetching:** Optimized to fetch in batches (default: 20 emails)
- **AI Summarization:** Uses existing LLMRouter with streaming
- **Scheduling:** APScheduler runs cycles at configurable intervals (default: 5 minutes)
- **Memory Usage:** Minimal - emails not cached unless MemoryStore provided

---

## 🚧 Limitations & Future Enhancements

### Current Limitations

1. IMAP library (`imaplib`) is synchronous - wrapped in `run_in_executor`
2. No email caching by default (requires optional MemoryStore)
3. Rules engine doesn't support time-based conditions yet
4. No email threading/conversation tracking

### Planned Enhancements

- [ ] Full async IMAP (when library available)
- [ ] Email threading and conversation grouping
- [ ] Attachment download and processing
- [ ] Calendar integration for meeting invites
- [ ] Machine learning-based priority detection
- [ ] Email templates with rich formatting

---

## 📞 Support & Contact

For issues or questions:
1. Check troubleshooting section above
2. Review logs in `orbit.comms.*` loggers
3. Test individual components manually
4. Verify credentials in Settings object

---

**End of Manual Guide**  
Generated by Orbit Communications System v2.0.0

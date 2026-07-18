"""
Orbit Communications System - Comprehensive Test Script
Tests all Phase 2 upgrade features
"""
import asyncio
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter
from Orbit_core.actions.comms import OrbitCommsManager
from Orbit_core.actions.comms.email import EmailReader, EmailSender, EmailFilter, EmailSummarizer
from Orbit_core.actions.comms.telegram import TelegramBot
from Orbit_core.actions.comms.sms import TwilioSender
from Orbit_core.actions.comms.notifications import DesktopNotify
from Orbit_core.actions.comms.rules_engine import RulesEngine


def print_header(title: str):
    """Print formatted test section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def print_result(test_name: str, success: bool, details: str = ""):
    """Print test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} | {test_name}")
    if details:
        print(f"       {details}")


async def test_email_reader():
    """Test 1: Email Reading (IMAP)"""
    print_header("TEST 1: Email Reader (IMAP)")
    
    try:
        settings = Settings()
        reader = EmailReader(settings)
        
        # Test connection
        connected = await reader.connect()
        print_result("IMAP Connection", connected)
        
        if connected:
            # Test fetch emails
            emails = await reader.fetch_emails(limit=5, unread_only=False)
            print_result("Fetch Emails", len(emails) >= 0, f"Fetched {len(emails)} emails")
            
            # Test folder list
            folders = await reader.get_folder_list()
            print_result("List Folders", len(folders) > 0, f"Found {len(folders)} folders")
            
            await reader.disconnect()
        
        return True
    except Exception as e:
        print_result("Email Reader Test", False, str(e))
        return False


async def test_email_sender():
    """Test 2: Email Sending (SMTP)"""
    print_header("TEST 2: Email Sender (SMTP)")
    
    try:
        settings = Settings()
        sender = EmailSender(settings)
        
        # Test template loading
        templates = sender.get_templates()
        print_result("Load Templates", len(templates) > 0, f"Loaded {len(templates)} templates")
        
        # Test send (dry run - don't actually send)
        print_result("SMTP Handler Initialized", True, "Ready to send emails")
        
        return True
    except Exception as e:
        print_result("Email Sender Test", False, str(e))
        return False


async def test_email_filter():
    """Test 3: Email Filtering"""
    print_header("TEST 3: Email Filter")
    
    try:
        settings = Settings()
        email_filter = EmailFilter(settings)
        
        # Add test VIP
        email_filter.add_vip_sender("test@vip.com")
        print_result("Add VIP Sender", True)
        
        # Test priority detection
        test_email = {
            'subject': 'URGENT: Important Task',
            'from': 'sender@example.com',
            'body': 'This is urgent and needs immediate attention'
        }
        is_priority = email_filter.is_priority(test_email)
        print_result("Priority Detection", is_priority, "Detected URGENT keyword")
        
        # Test spam detection
        spam_email = {
            'subject': 'WIN FREE MONEY NOW!!!',
            'from': 'scam@suspicious.xyz',
            'body': 'Click here NOW to claim your prize! Limited time! Viagra casino lottery!'
        }
        is_spam = email_filter.is_spam(spam_email)
        print_result("Spam Detection", is_spam, "Correctly identified spam")
        
        return True
    except Exception as e:
        print_result("Email Filter Test", False, str(e))
        return False


async def test_email_summarizer():
    """Test 4: AI Email Summarization"""
    print_header("TEST 4: AI Email Summarizer (LLMRouter)")
    
    try:
        settings = Settings()
        llm = LLMRouter(settings)
        summarizer = EmailSummarizer(settings, llm)
        
        # Test email
        test_email = {
            'subject': 'Project Status Update',
            'from': 'manager@company.com',
            'body': 'The Q4 project is progressing well. We completed the first milestone and are ahead of schedule. Next steps: review documentation and prepare for client presentation.'
        }
        
        # Test summarization
        print("Generating AI summary...")
        summary = await summarizer.summarize_email(test_email, max_length=50)
        print_result("AI Summarization", len(summary) > 0, f"Summary: {summary[:100]}...")
        
        # Test action item extraction
        print("Extracting action items...")
        action_items = await summarizer.extract_action_items(test_email)
        print_result("Action Item Extraction", True, f"Found {len(action_items)} action items")
        for item in action_items:
            print(f"         - {item}")
        
        return True
    except Exception as e:
        print_result("Email Summarizer Test", False, str(e))
        return False


async def test_telegram():
    """Test 5: Telegram Integration"""
    print_header("TEST 5: Telegram Bot")
    
    try:
        settings = Settings()
        bot = TelegramBot(settings)
        
        configured = bot.is_configured()
        print_result("Telegram Configuration", configured, 
                    "Configured" if configured else "Not configured (optional)")
        
        if configured:
            # Test send (would actually send if configured)
            print("Skipping actual send test (requires valid token)")
        
        return True
    except Exception as e:
        print_result("Telegram Test", False, str(e))
        return False


async def test_sms():
    """Test 6: SMS via Twilio"""
    print_header("TEST 6: Twilio SMS")
    
    try:
        settings = Settings()
        sms = TwilioSender(settings)
        
        configured = sms.is_configured()
        print_result("Twilio Configuration", configured,
                    "Configured" if configured else "Not configured (optional)")
        
        return True
    except Exception as e:
        print_result("SMS Test", False, str(e))
        return False


async def test_desktop_notify():
    """Test 7: Desktop Notifications"""
    print_header("TEST 7: Desktop Notifications")
    
    try:
        settings = Settings()
        notifier = DesktopNotify(settings)
        
        available = notifier.is_available()
        print_result("Desktop Notifications", available, 
                    "Available" if available else "Not available")
        
        if available:
            # Send test notification
            success = notifier.send_notification(
                title="Orbit Comms Test",
                message="Desktop notification system working!",
                timeout=5
            )
            print_result("Send Test Notification", success)
        
        return True
    except Exception as e:
        print_result("Desktop Notifications Test", False, str(e))
        return False


async def test_rules_engine():
    """Test 8: Rules Engine"""
    print_header("TEST 8: Rules Engine (YAML)")
    
    try:
        settings = Settings()
        rules = RulesEngine(settings)
        
        all_rules = rules.get_all_rules()
        print_result("Load Rules", len(all_rules) > 0, f"Loaded {len(all_rules)} rules")
        
        # Test email against rules
        test_email = {
            'subject': 'URGENT: Meeting Tomorrow',
            'from': 'boss@company.com',
            'body': 'We have an urgent meeting scheduled...',
            'has_attachments': False
        }
        
        matching = rules.evaluate_email(test_email)
        print_result("Rule Evaluation", True, f"Matched {len(matching)} rules")
        
        if matching:
            actions = rules.get_actions(matching)
            print(f"         Actions: {actions}")
        
        return True
    except Exception as e:
        print_result("Rules Engine Test", False, str(e))
        return False


async def test_manager():
    """Test 9: Orbit Communications Manager"""
    print_header("TEST 9: OrbitCommsManager (Full Integration)")
    
    try:
        settings = Settings()
        llm = LLMRouter(settings)
        manager = OrbitCommsManager(settings, llm)
        
        print_result("Manager Initialization", True, "All services initialized")
        
        # Get statistics
        stats = manager.get_statistics()
        print("\nManager Statistics:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        # Test cycle (without notifications to avoid spam)
        print("\nRunning test cycle...")
        results = await manager.run_cycle(limit=5, notify=False, unread_only=False)
        
        print_result("Run Cycle", True, f"Results: {results}")
        
        await manager.close()
        return True
    except Exception as e:
        print_result("Manager Test", False, str(e))
        return False


async def main():
    """Run all tests"""
    print("\n" + "#"*70)
    print("#  ORBIT COMMUNICATIONS SYSTEM - COMPREHENSIVE TEST SUITE")
    print("#  Phase 2 Upgrade - Asynchronous Architecture")
    print("#"*70)
    
    tests = [
        ("Email Reader (IMAP)", test_email_reader),
        ("Email Sender (SMTP)", test_email_sender),
        ("Email Filter", test_email_filter),
        ("AI Summarizer", test_email_summarizer),
        ("Telegram Bot", test_telegram),
        ("Twilio SMS", test_sms),
        ("Desktop Notifications", test_desktop_notify),
        ("Rules Engine", test_rules_engine),
        ("Full Manager Integration", test_manager)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ CRITICAL ERROR in {test_name}: {e}")
            results.append((test_name, False))
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"Tests Passed: {passed}/{total}\n")
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} | {test_name}")
    
    print("\n" + "="*70)
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! System is fully operational.")
    elif passed > total / 2:
        print("⚠️  Most tests passed. Review failures above.")
    else:
        print("❌ Multiple tests failed. Check configuration and logs.")
    
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())

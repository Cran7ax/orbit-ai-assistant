"""
Test script to verify email classification and authentication fixes
"""
import sys
sys.path.insert(0, r'C:\AAAA\Orbit Final')

from Orbit_core.config.settings import Settings
from Orbit_core.actions.email_voice_assistant import EmailVoiceAssistant
from Orbit_core.actions.communication import CommunicationService
from Orbit_core.llm.router import LLMRouter

# Initialize
settings = Settings()
llm_router = LLMRouter(settings)
comm_service = CommunicationService(settings)
email_assistant = EmailVoiceAssistant(settings=settings, communication_service=comm_service, llm_router=llm_router)

print("=" * 60)
print("TESTING EMAIL CLASSIFICATION FIX")
print("=" * 60)

# Test 1: "read my emails" should NOT trigger compose mode
test1_query = "read my emails"
print(f"\n✅ Test 1: Query = '{test1_query}'")

# Check which keywords match
check_match = any(keyword in test1_query.lower() for keyword in email_assistant.check_keywords)
compose_match = any(keyword in test1_query.lower() for keyword in email_assistant.compose_keywords)

print(f"   - Matches CHECK keywords: {check_match}")
print(f"   - Matches COMPOSE keywords: {compose_match}")

if check_match and not compose_match:
    print("   ✅ PASS: Correctly identifies as CHECK (read) operation")
elif compose_match:
    print("   ❌ FAIL: Incorrectly identifies as COMPOSE operation")
    print("   ⚠️  Bug still exists - 'email' keyword causing false match")
else:
    print("   ⚠️  No match found")

# Test 2: "any new emails" should trigger check mode
test2_query = "any new emails"
print(f"\n✅ Test 2: Query = '{test2_query}'")

check_match = any(keyword in test2_query.lower() for keyword in email_assistant.check_keywords)
compose_match = any(keyword in test2_query.lower() for keyword in email_assistant.compose_keywords)

print(f"   - Matches CHECK keywords: {check_match}")
print(f"   - Matches COMPOSE keywords: {compose_match}")

if check_match and not compose_match:
    print("   ✅ PASS: Correctly identifies as CHECK operation")
else:
    print("   ❌ FAIL: Classification incorrect")

print("\n" + "=" * 60)
print("TESTING EMAIL AUTHENTICATION")
print("=" * 60)

# Test credentials
print(f"\n📧 Email Configuration:")
print(f"   - Email: {settings.EMAIL_ADDRESS}")
print(f"   - Password: {'*' * len(settings.EMAIL_PASSWORD)} ({len(settings.EMAIL_PASSWORD)} chars)")
print(f"   - IMAP Server: {settings.IMAP_SERVER}:{settings.IMAP_PORT}")
print(f"   - SMTP Server: {settings.SMTP_SERVER}:{settings.SMTP_PORT}")

if len(settings.EMAIL_PASSWORD) == 16:
    print(f"   ✅ Password length is correct (16 characters for app password)")
else:
    print(f"   ⚠️  Password length is {len(settings.EMAIL_PASSWORD)} - should be 16 for Gmail app password")

# Test IMAP connection using the voice command processor
print("\n🔐 Testing Email Connection via Voice Command...")
try:
    result = email_assistant.process_voice_command("check my emails")
    print(f"   📧 Response: {result[:200]}...")
    
    if "error" in result.lower() and "authentication" in result.lower():
        print(f"   ❌ FAIL: Authentication error detected")
        print("   ⚠️  Check your Gmail settings:")
        print("      1. IMAP enabled in Gmail settings")
        print("      2. 2-Factor Authentication enabled")
        print("      3. App Password is correct: dzaqjjeyedsdtahy")
    elif "who would you like to email" in result.lower():
        print(f"   ❌ FAIL: Classification bug still exists!")
        print("      The command is being routed to COMPOSE instead of CHECK")
    elif "no new emails" in result.lower() or "you have" in result.lower():
        print(f"   ✅ PASS: Successfully connected and checked emails!")
    else:
        print(f"   ⚠️  Unexpected response - check output above")
except Exception as e:
    print(f"   ❌ ERROR: {str(e)}")

print("\n" + "=" * 60)
print("TEST SUMMARY")
print("=" * 60)
print("\n✅ Classification Fix: Check 'Test 1' and 'Test 2' results above")
print("✅ Authentication: Check IMAP connection result above")
print("\nIf both pass, your fixes are working correctly! 🎉")

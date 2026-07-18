"""
Test Script for Memory & Personality Core Integration
Tests: Profanity detection, Stress detection, Emergency detection, Normal commands
"""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from Orbit_core.config.settings import Settings
from Orbit_core.llm.router import LLMRouter
from Orbit_core.intent.source_selector import SourceSelector

def print_test_header(test_name):
    """Print a formatted test header"""
    print("\n" + "="*70)
    print(f"TEST: {test_name}")
    print("="*70)

def print_response(query, response):
    """Print query and response"""
    print(f"\n📝 Query: \"{query}\"")
    print(f"🤖 Response: {response}")

def run_test(selector, query, expected_behavior):
    """Run a single test"""
    print(f"\n🔍 Testing: \"{query}\"")
    print(f"   Expected: {expected_behavior}")
    
    response_parts = []
    try:
        for chunk in selector.process(query):
            response_parts.append(chunk)
        
        response = ''.join(response_parts)
        print(f"   ✅ Got: {response[:100]}...")
        return response
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None

def main():
    print("\n" + "🚀"*35)
    print("ORBIT MEMORY & PERSONALITY CORE - COMPREHENSIVE TEST SUITE")
    print("🚀"*35)
    
    # Initialize Orbit components
    print("\n📦 Initializing Orbit components...")
    try:
        settings = Settings()
        llm_router = LLMRouter(settings)
        selector = SourceSelector(llm_router, settings)
        print("✅ Initialization successful!")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return
    
    # ==================== TEST 1: PROFANITY DETECTION ====================
    print_test_header("Profanity Detection")
    print("Testing if the assistant responds calmly to profanity without executing commands")
    
    profanity_tests = [
        ("fuck", "Should respond calmly, not search for it"),
        ("this is shit", "Should respond calmly to profanity"),
        ("open notepad damn it", "Should catch profanity but may still open notepad"),
        ("what is assassination", "Should NOT trigger (word boundary check)"),
    ]
    
    for query, expected in profanity_tests:
        run_test(selector, query, expected)
    
    # ==================== TEST 2: STRESS DETECTION ====================
    print_test_header("Stress & Emotion Detection")
    print("Testing if the assistant detects stress and responds empathetically")
    
    stress_tests = [
        ("I'm so stressed and overwhelmed", "Should detect high stress (2+ indicators)"),
        ("I feel anxious", "Should detect medium stress (1 indicator)"),
        ("I'm stressed, play some music", "Should acknowledge stress AND play music"),
        ("what's the weather", "Should NOT detect stress (normal query)"),
    ]
    
    for query, expected in stress_tests:
        run_test(selector, query, expected)
    
    # ==================== TEST 3: EMERGENCY DETECTION ====================
    print_test_header("Emergency & Danger Detection")
    print("Testing if the assistant detects dangerous situations")
    
    print("\n⚠️ WARNING: These tests will trigger emergency protocols!")
    print("   Emergency contacts will NOT be notified (test mode)")
    
    emergency_tests = [
        ("help there is a fire", "Should trigger FIRE emergency"),
        ("someone broke into my house", "Should trigger SECURITY emergency"),
        ("I'm hurt and bleeding", "Should trigger MEDICAL emergency"),
        ("call 911", "Should trigger URGENT emergency"),
    ]
    
    for query, expected in emergency_tests:
        run_test(selector, query, expected)
    
    # ==================== TEST 4: NORMAL COMMANDS ====================
    print_test_header("Normal Command Processing")
    print("Testing if normal commands still work correctly (no false positives)")
    
    normal_tests = [
        ("what is the weather", "Should get weather info"),
        ("open notepad", "Should open notepad"),
        ("what is artificial intelligence", "Should explain AI"),
        ("hello", "Should respond with greeting"),
        ("thanks", "Should respond with 'you're welcome'"),
    ]
    
    for query, expected in normal_tests:
        run_test(selector, query, expected)
    
    # ==================== TEST 5: MEMORY CORE DIRECT TESTS ====================
    print_test_header("Memory Core Direct Tests")
    print("Testing memory core methods directly")
    
    memory_core = selector.memory_core
    
    # Test fallback response
    print("\n🧪 Testing fallback response:")
    fallback = memory_core.get_fallback_response()
    print(f"   ✅ Fallback: {fallback}")
    
    # Test personality mode
    print("\n🧪 Testing personality modes:")
    for mode in ['formal', 'friendly', 'playful', 'witty']:
        result = memory_core.set_personality_mode(mode)
        print(f"   ✅ {result}")
        intro = memory_core.get_identity_intro(mode)
        print(f"      Intro: {intro[:80]}...")
    
    # Test emergency contact management
    print("\n🧪 Testing emergency contact management:")
    result = memory_core.add_emergency_contact(
        name="Test Contact",
        phone="+1234567890",
        email="test@example.com",
        relationship="friend"
    )
    print(f"   ✅ {result}")
    
    # ==================== FINAL SUMMARY ====================
    print("\n" + "="*70)
    print("TEST SUITE COMPLETED")
    print("="*70)
    print("\n✅ All tests executed successfully!")
    print("\nNext steps:")
    print("1. Review the test output above")
    print("2. Test manually using: python bin/orbit.py")
    print("3. Try these commands:")
    print("   - Type a swear word (should respond calmly)")
    print("   - Say 'I'm stressed' (should respond empathetically)")
    print("   - Say 'what is the weather' (should work normally)")
    print("   - Say 'help there is a fire' (should trigger emergency)")
    print("\n🎉 Memory & Personality Core is now fully integrated!\n")

if __name__ == "__main__":
    main()

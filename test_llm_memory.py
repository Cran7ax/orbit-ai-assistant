"""
Test Script for LLM-Powered Memory Core
Tests dynamic memory operations with zero hardcoding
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

def run_memory_test(selector, query, expected_log_pattern=None):
    """Run a memory test and capture response"""
    print(f"\n📝 You: {query}")
    
    response_parts = []
    try:
        for chunk in selector.process(query):
            response_parts.append(chunk)
        
        response = ''.join(response_parts)
        print(f"🤖 MindLab: {response}")
        
        if expected_log_pattern:
            print(f"   Expected log: {expected_log_pattern}")
        
        return response
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None

def main():
    print("\n" + "🧠"*35)
    print("LLM-POWERED MEMORY CORE - ZERO HARDCODING TEST")
    print("🧠"*35)
    
    # Initialize Orbit components
    print("\n📦 Initializing MindLab AI...")
    try:
        settings = Settings()
        llm_router = LLMRouter(settings)
        selector = SourceSelector(llm_router, settings)
        print(f"✅ Initialization successful!")
        print(f"   Assistant Name: {settings.ASSISTANT_NAME}")
        print(f"   Database: {settings.DB_PATH}")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return
    
    # ==================== TEST 1: STORE OPERATIONS ====================
    print_test_header("Store Operations (LLM Parses Intent → Database)")
    
    print("\nThe LLM will analyze each query and generate a JSON command.")
    print("Watch for [Memory Core] logs showing the parsed command.")
    
    run_memory_test(
        selector, 
        "Hi, my name is Dev.",
        'Expected: {"action": "store", "category": "user_profile", "key": "name", "value": "Dev"}'
    )
    
    run_memory_test(
        selector,
        "Remember that my favorite project is the NeuraTech MindLab.",
        'Expected: {"action": "store", "category": "user_facts", "key": "favorite_project", ...}'
    )
    
    run_memory_test(
        selector,
        "My car is blue.",
        'Expected: {"action": "store", "category": "user_facts", "key": "car_color", "value": "blue"}'
    )
    
    run_memory_test(
        selector,
        "Remember that I study at Marwadi University.",
        'Expected: {"action": "store", "category": "user_facts", "key": "university", ...}'
    )
    
    # ==================== TEST 2: RETRIEVE OPERATIONS ====================
    print_test_header("Retrieve Operations (LLM Parses Query → Database Lookup)")
    
    run_memory_test(
        selector,
        "What is my name?",
        'Expected: {"action": "retrieve", "category": "user_profile", "key": "name", ...}'
    )
    
    run_memory_test(
        selector,
        "What's my favorite project?",
        'Expected: {"action": "retrieve", "category": "user_facts", "key": "favorite_project", ...}'
    )
    
    run_memory_test(
        selector,
        "What color is my car?",
        'Expected: {"action": "retrieve", "category": "user_facts", "key": "car_color", ...}'
    )
    
    run_memory_test(
        selector,
        "Where do I study?",
        'Expected: {"action": "retrieve", "category": "user_facts", "key": "university", ...}'
    )
    
    # ==================== TEST 3: SUMMARY OPERATIONS ====================
    print_test_header("Summary Operations (What Do You Remember?)")
    
    run_memory_test(
        selector,
        "What do you remember about me?",
        'Expected: {"action": "summary", "category": null, ...}'
    )
    
    run_memory_test(
        selector,
        "What do you know about me?",
        'Expected: {"action": "summary", ...}'
    )
    
    # ==================== TEST 4: DELETE OPERATIONS ====================
    print_test_header("Delete Operations (Forget Specific Information)")
    
    run_memory_test(
        selector,
        "Forget my favorite project.",
        'Expected: {"action": "delete", "category": "user_facts", "key": "favorite_project", ...}'
    )
    
    run_memory_test(
        selector,
        "What's my favorite project?",
        'Expected: Should return "I don\'t remember" or LLM fallback'
    )
    
    # ==================== TEST 5: NONE CLASSIFICATION ====================
    print_test_header("None Classification (General Questions)")
    
    print("\nThese should be classified as 'none' and passed to general LLM:")
    
    run_memory_test(
        selector,
        "Who is Albert Einstein?",
        'Expected: {"action": "none", ...} → Pass to general LLM'
    )
    
    run_memory_test(
        selector,
        "What is the weather?",
        'Expected: Should route to weather handler (not memory)'
    )
    
    # ==================== TEST 6: EDGE CASES ====================
    print_test_header("Edge Cases (LLM Intelligence Test)")
    
    run_memory_test(
        selector,
        "Remember that my birthday is March 15th.",
        'Expected: LLM should extract key="birthday", value="March 15th"'
    )
    
    run_memory_test(
        selector,
        "When is my birthday?",
        'Expected: LLM should retrieve key="birthday"'
    )
    
    run_memory_test(
        selector,
        "Remember I love pizza.",
        'Expected: LLM should extract key like "favorite_food" or similar'
    )
    
    # ==================== FINAL SUMMARY ====================
    print("\n\n" + "="*70)
    print("TEST SUITE COMPLETED")
    print("="*70)
    
    print("\n✅ LLM-Powered Memory Core Features:")
    print("   - Zero hardcoding (LLM parses all commands)")
    print("   - Dynamic key extraction (LLM decides keys)")
    print("   - Flexible category assignment")
    print("   - Automatic classification (store/retrieve/delete/summary/none)")
    print("   - Smart fallback to general LLM for non-memory queries")
    
    print("\n🎯 Key Advantages:")
    print("   - No need to update code for new memory types")
    print("   - Natural language understanding")
    print("   - Handles variations in phrasing")
    print("   - Graceful degradation on errors")
    
    print("\n📚 Next Steps:")
    print("   1. Test interactively: python bin/orbit.py")
    print("   2. Try: 'my name is [your name]'")
    print("   3. Try: 'what is my name?'")
    print("   4. Try: 'what do you remember about me?'")
    
    print("\n🧠 MindLab AI - NeuraTech Club Memory System Ready!\n")

if __name__ == "__main__":
    main()

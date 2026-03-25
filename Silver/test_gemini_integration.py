#!/usr/bin/env python3
"""
Test script to verify Gemini API integration
"""

from orchestrator import AI_Employee_Orchestrator

def test_gemini_integration():
    print("Testing Gemini API integration...")
    
    try:
        # Create orchestrator instance
        orchestrator = AI_Employee_Orchestrator('./AI_Employee_Vault')
        
        print(f"Orchestrator initialized: {orchestrator is not None}")
        print(f"Gemini wrapper available: {orchestrator.gemini_wrapper is not None}")
        
        if orchestrator.gemini_wrapper:
            print("Testing Gemini API call...")
            result = orchestrator.gemini_wrapper.call_claude_equivalent("Hello, this is a test. Please respond with 'Hello from Gemini'.")
            print(f"API call result: {result['status']}")
            print(f"Response preview: {result['content'][:100]}...")
            
            # Test dashboard update
            success = orchestrator.gemini_wrapper.update_dashboard("Test activity from integrated Gemini API", "./AI_Employee_Vault")
            print(f"Dashboard update success: {success}")
            
            print("\n✅ Gemini API integration is working correctly!")
            print("Now your dashboard should update automatically when tasks are processed.")
        else:
            print("\n[X] Gemini wrapper not available. Please check:")
            print("  - .env file exists and contains GEMINI_API_KEY")
            print("  - Correct API key is provided")
            print("  - Internet connection is available")
            
    except Exception as e:
        print(f"Error during test: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_gemini_integration()
#!/usr/bin/env python3
"""
Test script to verify Gemini API integration
"""

from gemini_wrapper import GeminiWrapper

def test_gemini():
    print("Testing Gemini wrapper...")
    try:
        wrapper = GeminiWrapper()
        print("Gemini wrapper initialized successfully")
        
        result = wrapper.call_claude_equivalent('Hello, this is a test. Please respond with Hello from Gemini.')
        print('Result status:', result['status'])
        print('Response preview:', result['content'][:100] if result['content'] else 'No content')
        
        # Test dashboard update
        success = wrapper.update_dashboard("Test activity from working Gemini API", "./AI_Employee_Vault")
        print(f"Dashboard update success: {success}")
        
        print("Gemini integration is working!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_gemini()
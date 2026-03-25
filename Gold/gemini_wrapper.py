"""
Gemini API Wrapper for AI Employee
Simulates Claude Code functionality using Gemini API
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
from typing import Dict, Any, List
import time
import logging
from datetime import datetime


class GeminiWrapper:
    """
    Wrapper class to use Gemini API as a substitute for Claude Code
    """

    def __init__(self):
        # Set up logging first
        log_dir = Path("./AI_Employee_Vault/Logs")
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f"gemini_wrapper_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        
        # Load environment variables
        load_dotenv()
        
        # Get API key from .env file
        api_key = os.getenv('GEMINI_API_KEY')
        
        if not api_key:
            self.logger.error("GEMINI_API_KEY not found in .env file")
            raise ValueError("GEMINI_API_KEY not found in .env file")
        
        # Configure the API key
        genai.configure(api_key=api_key)

        # Initialize the model - use stable gemini-1.5-flash
        model_names = [
            'gemini-1.5-flash',  # Stable, fast, free tier
            'gemini-pro',        # Fallback
        ]

        self.model = None
        for model_name in model_names:
            try:
                self.model = genai.GenerativeModel(model_name)
                self.logger.info(f"Successfully initialized model: {model_name}")
                break
            except Exception as e:
                self.logger.warning(f"Failed to initialize model {model_name}: {str(e)}")
                continue

        if self.model is None:
            # Last fallback
            try:
                self.model = genai.GenerativeModel('gemini-pro')
                self.logger.info("Initialized default model: gemini-pro")
            except Exception as e:
                error_msg = f"Could not initialize any Gemini model: {str(e)}"
                self.logger.error(error_msg)
                raise Exception(error_msg)

        self.logger.info("Gemini Wrapper initialized successfully")

    def call_claude_equivalent(self, prompt: str) -> Dict[str, Any]:
        """
        Call Gemini API with the given prompt (same as orchestrator uses)
        This is the SAME method used for email replies and other AI features
        Falls back to Ollama (local) if Gemini quota exceeded
        """
        try:
            self.logger.info(f"Calling Gemini API with prompt: {prompt[:100]}...")

            # Generate content using Gemini
            response = self.model.generate_content(prompt)

            result = {
                "content": response.text if response.text else "No response generated",
                "status": "success",
                "timestamp": datetime.now().isoformat()
            }

            self.logger.info("Gemini API call completed successfully")
            return result

        except Exception as e:
            error_msg = str(e)
            
            # Check if it's a quota error
            if "429" in error_msg or "quota" in error_msg.lower():
                self.logger.warning("Gemini quota exceeded, trying Ollama...")
                try:
                    # Fallback to Ollama (local, free, unlimited)
                    return self._call_ollama_fallback(prompt)
                except Exception as ollama_error:
                    self.logger.error(f"Ollama also failed: {ollama_error}")
            
            # Return error
            return {
                "content": f"Error: {error_msg}",
                "status": "error",
                "timestamp": datetime.now().isoformat()
            }
    
    def _call_ollama_fallback(self, prompt: str) -> Dict[str, Any]:
        """
        Fallback to Ollama when Gemini quota exceeded
        Uses phi3 model (1.8GB, fast)
        """
        import requests
        
        ollama_url = "http://localhost:11434/api/generate"
        
        payload = {
            "model": "phi3",
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "max_tokens": 500
            }
        }
        
        try:
            response = requests.post(ollama_url, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()
            
            content = result.get('response', '').strip()
            
            if content:
                return {
                    "content": content,
                    "status": "success",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                raise Exception("Empty response from Ollama")
                
        except requests.exceptions.ConnectionError:
            raise Exception("Ollama not running. Start: ollama serve")
        except requests.exceptions.Timeout:
            raise Exception("Ollama timeout")
        except Exception as e:
            raise Exception(f"Ollama error: {str(e)}")

    def process_task_with_gemini(self, task_description: str, context: str = "") -> Dict[str, Any]:
        """
        Process a task using Gemini API with proper context
        """
        full_prompt = f"""
        You are an AI Employee tasked with processing the following:

        TASK DESCRIPTION:
        {task_description}

        CONTEXT:
        {context}

        Please provide a detailed response that addresses the task. If this involves file manipulation,
        provide clear instructions that can be converted to file operations. If this involves planning,
        create a step-by-step plan. If this involves communication, draft the appropriate message.

        Respond in a structured format that can be used by the AI Employee system.
        """

        return self.call_claude_equivalent(full_prompt)

    def generate_plan(self, task_description: str) -> Dict[str, Any]:
        """
        Generate a plan for a complex task using Gemini
        """
        plan_prompt = f"""
        Create a detailed plan for the following task:

        TASK: {task_description}

        Please provide:
        1. A breakdown of the task into smaller steps
        2. The priority of each step
        3. Any resources needed
        4. Success criteria
        5. Potential challenges and how to overcome them

        Format the response as a structured plan that can be followed step by step.
        """

        return self.call_claude_equivalent(plan_prompt)

    def update_dashboard(self, activity: str, vault_path: str) -> bool:
        """
        Update the dashboard with the given activity
        """
        try:
            dashboard_path = Path(vault_path) / "Dashboard.md"
            
            if not dashboard_path.exists():
                # Create a basic dashboard if it doesn't exist
                initial_content = f"""# AI Employee Dashboard

## Executive Summary
Welcome to your AI Employee Dashboard. This is the central hub for monitoring your personal and business activities.

## Today's Date
{datetime.now().strftime('%Y-%m-%d')}

## Active Tasks
- [ ] Review incoming messages
- [ ] Process new emails
- [ ] Update business metrics
- [ ] Schedule appointments

## Recent Activity
- [ ] {activity}

## Pending Actions
- [ ] No pending actions

## Business Goals Progress
- [ ] Current goals not loaded

## Alerts & Notifications
- [ ] No alerts

---
_Last updated: {datetime.now().strftime('%Y-%m-%d')} at {datetime.now().strftime('%H:%M:%S')}_"""
                
                with open(dashboard_path, 'w', encoding='utf-8') as f:
                    f.write(initial_content)
            else:
                # Update existing dashboard
                with open(dashboard_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Find the Recent Activity section and add the new activity
                lines = content.split('\n')
                updated_lines = []
                activity_section_found = False

                for line in lines:
                    updated_lines.append(line)
                    if line.strip() == "## Recent Activity":
                        activity_section_found = True
                    elif activity_section_found and line.startswith('- [ ] No recent activity recorded'):
                        # Replace the placeholder
                        updated_lines[-1] = f"- [ ] {activity}"
                        activity_section_found = False  # Reset flag
                    elif activity_section_found and line.startswith('- [') and not line.startswith('- [ ]'):
                        # Insert before the first actual activity item
                        updated_lines.insert(-1, f"- [ ] {activity}")
                        activity_section_found = False  # Reset flag

                # If no activity section was found, append it
                if not any('## Recent Activity' in line for line in updated_lines):
                    updated_lines.extend([
                        '',
                        '## Recent Activity',
                        f'- [ ] {activity}'
                    ])

                # Write back to dashboard
                with open(dashboard_path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(updated_lines))

            self.logger.info(f"Dashboard updated with activity: {activity}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to update dashboard: {str(e)}")
            return False


def main():
    """
    Test the Gemini Wrapper
    """
    try:
        gemini_wrapper = GeminiWrapper()
        print("Gemini Wrapper initialized successfully!")
        
        # Test a simple call
        test_result = gemini_wrapper.call_claude_equivalent("Hello, this is a test. Please respond with 'Hello from Gemini'.")
        print(f"Test response: {test_result['content'][:100]}...")
        
        # Test dashboard update
        success = gemini_wrapper.update_dashboard("Test activity from Gemini API", "./AI_Employee_Vault")
        print(f"Dashboard update success: {success}")
        
    except Exception as e:
        print(f"Error initializing Gemini Wrapper: {str(e)}")


if __name__ == "__main__":
    main()
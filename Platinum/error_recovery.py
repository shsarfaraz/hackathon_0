"""
Error Recovery and Graceful Degradation System for AI Employee
Handles failures gracefully and implements retry logic
Gold Tier Requirement
"""

import os
import sys
import time
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from functools import wraps
import traceback


class ErrorRecoverySystem:
    """
    Manages error recovery and graceful degradation
    Implements retry logic, circuit breakers, and fallback mechanisms
    """

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.logger = self.setup_logging()
        self.errors_dir = self.vault_path / "Errors"
        self.logs_dir = self.vault_path / "Logs"
        self.state_file = self.logs_dir / "error_recovery_state.json"
        
        # Ensure directories exist
        self.errors_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        # Load state
        self.state = self._load_state()
        
        # Circuit breaker settings
        self.circuit_breakers = {}
        self.failure_threshold = 5
        self.recovery_timeout = 300  # 5 minutes
        self.half_open_requests = 3

    def setup_logging(self):
        """Set up logging"""
        log_file = self.logs_dir / f"error_recovery_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        return logging.getLogger(__name__)

    def _load_state(self) -> Dict[str, Any]:
        """Load error recovery state"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {
            "circuit_breakers": {},
            "retry_counts": {},
            "last_errors": {}
        }

    def _save_state(self):
        """Save error recovery state"""
        try:
            with open(self.state_file, 'w') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save state: {str(e)}")

    def with_retry(self, max_attempts: int = 3, base_delay: float = 1.0, max_delay: float = 60.0):
        """
        Decorator for adding retry logic to functions
        Uses exponential backoff
        """
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                func_name = func.__name__
                last_exception = None
                
                for attempt in range(max_attempts):
                    try:
                        return func(*args, **kwargs)
                    except Exception as e:
                        last_exception = e
                        self.logger.warning(f"{func_name} attempt {attempt + 1} failed: {str(e)}")
                        
                        if attempt < max_attempts - 1:
                            # Calculate delay with exponential backoff
                            delay = min(base_delay * (2 ** attempt), max_delay)
                            self.logger.info(f"Retrying {func_name} in {delay:.1f} seconds...")
                            time.sleep(delay)
                        
                        # Record error
                        self._record_error(func_name, e)
                
                # All attempts failed
                self.logger.error(f"{func_name} failed after {max_attempts} attempts")
                self._handle_permanent_failure(func_name, last_exception)
                raise last_exception
            
            return wrapper
        return decorator

    def _record_error(self, func_name: str, error: Exception):
        """Record error for tracking"""
        error_key = func_name
        
        if error_key not in self.state["retry_counts"]:
            self.state["retry_counts"][error_key] = 0
            self.state["last_errors"][error_key] = []
        
        self.state["retry_counts"][error_key] += 1
        
        # Keep last 10 errors
        self.state["last_errors"][error_key].append({
            "timestamp": datetime.now().isoformat(),
            "error": str(error),
            "type": type(error).__name__
        })
        self.state["last_errors"][error_key] = self.state["last_errors"][error_key][-10:]
        
        self._save_state()

    def _handle_permanent_failure(self, func_name: str, error: Exception):
        """Handle permanent failure after all retries exhausted"""
        # Create error file
        error_file = self.errors_dir / f"{func_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        content = f"""---
function: {func_name}
error_type: {type(error).__name__}
timestamp: {datetime.now().isoformat()}
severity: high
status: needs_review
---

# Permanent Failure: {func_name}

## Error Details
- **Type:** {type(error).__name__}
- **Message:** {str(error)}
- **Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Stack Trace
```
{traceback.format_exc()}
```

## Recent Error History
"""
        
        if func_name in self.state.get("last_errors", {}):
            for i, err in enumerate(self.state["last_errors"][func_name][-5:], 1):
                content += f"\n{i}. [{err['timestamp']}] {err['type']}: {err['error']}\n"
        
        content += f"""
## Recovery Actions
- [ ] Review error and determine root cause
- [ ] Check external dependencies (APIs, services)
- [ ] Verify credentials and configurations
- [ ] Retry manually or implement fix
- [ ] Move this file to /Done after resolution
"""
        
        error_file.write_text(content, encoding='utf-8')
        self.logger.error(f"Error file created: {error_file}")

    def circuit_breaker(self, service_name: str):
        """
        Circuit breaker decorator for external services
        Prevents cascading failures
        """
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Check circuit breaker state
                cb_state = self._get_circuit_breaker_state(service_name)
                
                if cb_state["state"] == "open":
                    # Check if recovery timeout has passed
                    if datetime.now() > cb_state["opened_at"] + timedelta(seconds=self.recovery_timeout):
                        self.logger.info(f"Circuit breaker {service_name} entering half-open state")
                        cb_state["state"] = "half-open"
                        cb_state["half_open_requests"] = self.half_open_requests
                    else:
                        # Circuit is open, fail fast
                        self.logger.warning(f"Circuit breaker {service_name} is OPEN - failing fast")
                        raise Exception(f"Circuit breaker open for {service_name}")
                
                try:
                    result = func(*args, **kwargs)
                    
                    # Success - update circuit breaker
                    if cb_state["state"] == "half-open":
                        cb_state["half_open_requests"] -= 1
                        if cb_state["half_open_requests"] <= 0:
                            self.logger.info(f"Circuit breaker {service_name} closed - service recovered")
                            cb_state["state"] = "closed"
                            cb_state["failure_count"] = 0
                    else:
                        cb_state["failure_count"] = 0
                    
                    self._set_circuit_breaker_state(service_name, cb_state)
                    return result
                    
                except Exception as e:
                    # Failure - update circuit breaker
                    cb_state["failure_count"] = cb_state.get("failure_count", 0) + 1
                    
                    if cb_state["state"] == "half-open":
                        self.logger.warning(f"Circuit breaker {service_name} reopening - service not ready")
                        cb_state["state"] = "open"
                        cb_state["opened_at"] = datetime.now()
                    elif cb_state["failure_count"] >= self.failure_threshold:
                        self.logger.error(f"Circuit breaker {service_name} OPENED after {cb_state['failure_count']} failures")
                        cb_state["state"] = "open"
                        cb_state["opened_at"] = datetime.now()
                    
                    self._set_circuit_breaker_state(service_name, cb_state)
                    raise
            
            return wrapper
        return decorator

    def _get_circuit_breaker_state(self, service_name: str) -> Dict[str, Any]:
        """Get circuit breaker state for a service"""
        if service_name not in self.state["circuit_breakers"]:
            self.state["circuit_breakers"][service_name] = {
                "state": "closed",
                "failure_count": 0,
                "opened_at": None,
                "half_open_requests": 0
            }
            self._save_state()
        
        return self.state["circuit_breakers"][service_name]

    def _set_circuit_breaker_state(self, service_name: str, state: Dict[str, Any]):
        """Set circuit breaker state for a service"""
        self.state["circuit_breakers"][service_name] = state
        self._save_state()

    def graceful_degradation(self, primary_func: Callable, fallback_func: Callable = None, fallback_value: Any = None):
        """
        Execute primary function with fallback on failure
        Provides graceful degradation when services are unavailable
        """
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    self.logger.warning(f"Primary function failed, attempting degradation: {str(e)}")
                    
                    # Try fallback function if provided
                    if fallback_func:
                        try:
                            return fallback_func(*args, **kwargs)
                        except Exception as fallback_error:
                            self.logger.error(f"Fallback function also failed: {str(fallback_error)}")
                    
                    # Return fallback value if provided
                    if fallback_value is not None:
                        return fallback_value
                    
                    # Return None as last resort
                    self.logger.error(f"No fallback available for {func.__name__}")
                    return None
            
            return wrapper
        return decorator

    def get_health_status(self) -> Dict[str, Any]:
        """Get overall system health status"""
        status = {
            "timestamp": datetime.now().isoformat(),
            "circuit_breakers": {},
            "error_counts": {},
            "overall_health": "healthy"
        }
        
        # Check circuit breakers
        open_circuits = 0
        for service, cb_state in self.state.get("circuit_breakers", {}).items():
            status["circuit_breakers"][service] = cb_state["state"]
            if cb_state["state"] == "open":
                open_circuits += 1
        
        # Check error counts
        for func_name, count in self.state.get("retry_counts", {}).items():
            status["error_counts"][func_name] = count
        
        # Determine overall health
        if open_circuits > 3:
            status["overall_health"] = "critical"
        elif open_circuits > 0:
            status["overall_health"] = "degraded"
        elif sum(self.state.get("retry_counts", {}).values()) > 20:
            status["overall_health"] = "warning"
        
        return status

    def reset_circuit_breaker(self, service_name: str):
        """Manually reset a circuit breaker"""
        if service_name in self.state["circuit_breakers"]:
            self.state["circuit_breakers"][service_name] = {
                "state": "closed",
                "failure_count": 0,
                "opened_at": None,
                "half_open_requests": 0
            }
            self._save_state()
            self.logger.info(f"Circuit breaker {service_name} manually reset")
        else:
            self.logger.warning(f"No circuit breaker found for {service_name}")

    def clear_error_state(self, func_name: str = None):
        """Clear error state for a function or all functions"""
        if func_name:
            if func_name in self.state["retry_counts"]:
                del self.state["retry_counts"][func_name]
            if func_name in self.state["last_errors"]:
                del self.state["last_errors"][func_name]
        else:
            self.state["retry_counts"] = {}
            self.state["last_errors"] = {}
        
        self._save_state()
        self.logger.info(f"Error state cleared for {func_name or 'all functions'}")


# Global instance for easy access
_error_recovery = None

def get_error_recovery(vault_path: str = None) -> ErrorRecoverySystem:
    """Get or create global error recovery instance"""
    global _error_recovery
    
    if _error_recovery is None:
        if vault_path is None:
            vault_path = "./AI_Employee_Vault"
        _error_recovery = ErrorRecoverySystem(vault_path)
    
    return _error_recovery


# Convenience decorators
def retry(max_attempts: int = 3, base_delay: float = 1.0):
    """Convenience retry decorator"""
    recovery = get_error_recovery()
    return recovery.with_retry(max_attempts, base_delay)


def circuit_breaker(service_name: str):
    """Convenience circuit breaker decorator"""
    recovery = get_error_recovery()
    return recovery.circuit_breaker(service_name)


def graceful_degradation(fallback_value: Any = None):
    """Convenience graceful degradation decorator"""
    recovery = get_error_recovery()
    return recovery.graceful_degradation(lambda: None, fallback_value=fallback_value)


# Main entry point for testing
def main():
    """Test error recovery system"""
    vault_path = Path("./AI_Employee_Vault")
    recovery = ErrorRecoverySystem(str(vault_path))
    
    # Test circuit breaker
    @recovery.circuit_breaker("test_service")
    def failing_function():
        raise Exception("Simulated failure")
    
    # Test retry
    @recovery.with_retry(max_attempts=3, base_delay=0.5)
    def retry_function():
        print("Attempting...")
        raise Exception("Retry test")
    
    # Get health status
    health = recovery.get_health_status()
    print(json.dumps(health, indent=2))


if __name__ == "__main__":
    main()

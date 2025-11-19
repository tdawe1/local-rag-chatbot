import subprocess
import shlex
from typing import List, Tuple
import config

class SafetyGuard:
    def __init__(self, allowed_commands: List[str] = None):
        self.allowed_commands = allowed_commands or config.ALLOWED_COMMANDS
    
    def validate_command(self, command: str) -> Tuple[bool, str]:
        parts = shlex.split(command)
        if not parts:
            return False, "Empty command"
        
        base_command = parts[0]
        
        if base_command not in self.allowed_commands:
            return False, f"Command '{base_command}' not in allowed list: {self.allowed_commands}"
        
        for part in parts:
            if any(char in part for char in [';', '|', '&', '>', '<', '`', '$']):
                return False, f"Potentially dangerous characters detected in: {part}"
        
        return True, "Command validated"
    
    def execute_safe_command(self, command: str, timeout: int = 5) -> Tuple[bool, str]:
        is_valid, message = self.validate_command(command)
        if not is_valid:
            return False, f"Validation failed: {message}"
        
        try:
            result = subprocess.run(
                shlex.split(command),
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False
            )
            
            output = result.stdout if result.stdout else result.stderr
            return result.returncode == 0, output
        
        except subprocess.TimeoutExpired:
            return False, f"Command timed out after {timeout} seconds"
        except Exception as e:
            return False, f"Error executing command: {str(e)}"

def sanitize_input(text: str, max_length: int = 10000) -> str:
    if len(text) > max_length:
        text = text[:max_length]
    
    text = text.replace('\x00', '')
    
    return text.strip()

from typing import List, Dict, Any, Callable
import math
import os
from pathlib import Path
import config
from .safety import SafetyGuard

class Tool:
    def __init__(self, name: str, description: str, func: Callable):
        self.name = name
        self.description = description
        self.func = func
    
    def run(self, *args, **kwargs) -> str:
        try:
            return str(self.func(*args, **kwargs))
        except Exception as e:
            return f"Error: {str(e)}"

def calculator_tool(expression: str) -> str:
    try:
        allowed_names = {
            'abs': abs, 'round': round, 'min': min, 'max': max,
            'sum': sum, 'pow': pow,
            'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos,
            'tan': math.tan, 'pi': math.pi, 'e': math.e
        }
        
        code = compile(expression, '<string>', 'eval')
        
        for name in code.co_names:
            if name not in allowed_names:
                return f"Error: '{name}' is not allowed in expressions"
        
        result = eval(code, {"__builtins__": {}}, allowed_names)
        return str(result)
    
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

def file_search_tool(query: str, directory: str = "data/documents") -> str:
    try:
        path = Path(directory)
        if not path.exists():
            return f"Directory {directory} does not exist"
        
        results = []
        for file_path in path.glob('**/*'):
            if file_path.is_file():
                if query.lower() in file_path.name.lower():
                    results.append(str(file_path))
                else:
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read(10000)
                            if query.lower() in content.lower():
                                results.append(str(file_path))
                    except Exception:
                        pass
        
        if results:
            return "Found in files:\n" + "\n".join(results[:10])
        else:
            return f"No files found matching '{query}'"
    
    except Exception as e:
        return f"Error searching files: {str(e)}"

def shell_tool(command: str) -> str:
    if not config.ENABLE_SHELL_TOOLS:
        return "Shell tools are disabled for safety. Enable in config.py"
    
    guard = SafetyGuard()
    success, result = guard.execute_safe_command(command)
    
    if success:
        return f"Command output:\n{result}"
    else:
        return f"Command failed: {result}"

def list_files_tool(directory: str = ".") -> str:
    try:
        path = Path(directory)
        if not path.exists():
            return f"Directory {directory} does not exist"
        
        files = []
        dirs = []
        
        for item in path.iterdir():
            if item.is_file():
                size = item.stat().st_size
                files.append(f"  {item.name} ({size} bytes)")
            elif item.is_dir():
                dirs.append(f"  {item.name}/")
        
        result = f"Contents of {directory}:\n"
        if dirs:
            result += "Directories:\n" + "\n".join(sorted(dirs)) + "\n"
        if files:
            result += "Files:\n" + "\n".join(sorted(files))
        
        return result if (dirs or files) else f"Directory {directory} is empty"
    
    except Exception as e:
        return f"Error listing directory: {str(e)}"

def get_tools(enable_shell: bool = None) -> List[Tool]:
    enable_shell = enable_shell if enable_shell is not None else config.ENABLE_SHELL_TOOLS
    
    tools = [
        Tool(
            name="calculator",
            description="Evaluate mathematical expressions. Examples: '2+2', 'sqrt(16)', 'sin(pi/2)'",
            func=calculator_tool
        ),
        Tool(
            name="file_search",
            description="Search for files by name or content. Usage: file_search('query', 'directory')",
            func=file_search_tool
        ),
        Tool(
            name="list_files",
            description="List files and directories in a path. Usage: list_files('path')",
            func=list_files_tool
        ),
    ]
    
    if enable_shell:
        tools.append(
            Tool(
                name="shell",
                description=f"Execute safe shell commands. Allowed: {config.ALLOWED_COMMANDS}",
                func=shell_tool
            )
        )
    
    return tools

def format_tools_for_prompt(tools: List[Tool]) -> str:
    tool_descriptions = []
    for tool in tools:
        tool_descriptions.append(f"- {tool.name}: {tool.description}")
    
    return "\n".join(tool_descriptions)

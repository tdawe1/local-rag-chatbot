from typing import List, Dict, Iterator
import re
import ollama
import config
from .tools import Tool, get_tools
from .rag_pipeline import RAGPipeline

class Agent:
    def __init__(
        self,
        rag_pipeline: RAGPipeline,
        tools: List[Tool] = None,
        max_iterations: int = None
    ):
        self.rag_pipeline = rag_pipeline
        self.tools = tools or get_tools()
        self.max_iterations = max_iterations or config.MAX_TOOL_ITERATIONS
        self.tool_map = {tool.name: tool for tool in self.tools}
    
    def _parse_tool_call(self, text: str) -> Dict:
        tool_pattern = r'TOOL:\s*(\w+)\s*\((.*?)\)'
        match = re.search(tool_pattern, text, re.IGNORECASE)
        
        if match:
            tool_name = match.group(1)
            args_str = match.group(2).strip()
            
            args = []
            if args_str:
                args = [arg.strip().strip('"\'') for arg in args_str.split(',')]
            
            return {
                'tool': tool_name,
                'args': args,
                'found': True
            }
        
        return {'found': False}
    
    def _execute_tool(self, tool_name: str, args: List[str]) -> str:
        if tool_name not in self.tool_map:
            return f"Error: Tool '{tool_name}' not found. Available tools: {list(self.tool_map.keys())}"
        
        tool = self.tool_map[tool_name]
        
        try:
            result = tool.run(*args)
            return result
        except Exception as e:
            return f"Error executing {tool_name}: {str(e)}"
    
    def _create_agent_prompt(self, query: str) -> str:
        tool_list = "\n".join([f"- {name}: {tool.description}" for name, tool in self.tool_map.items()])
        
        prompt = f"""You are an AI agent with access to tools. Answer the user's question, and if you need to use a tool, respond with:

TOOL: tool_name(arg1, arg2)

Available tools:
{tool_list}

User question: {query}

Think step by step. If you can answer directly, do so. If you need a tool, call it with the format above."""
        
        return prompt
    
    def run(self, query: str, use_rag: bool = True) -> Dict:
        history = []
        
        for iteration in range(self.max_iterations):
            if iteration == 0:
                current_query = self._create_agent_prompt(query)
            else:
                current_query = f"Previous result: {history[-1]['result']}\n\nContinue working on: {query}"
            
            response = self.rag_pipeline.query(current_query, use_rag=use_rag)
            
            if response['error']:
                return {
                    'answer': response['answer'],
                    'history': history,
                    'error': True
                }
            
            answer = response['answer']
            
            tool_call = self._parse_tool_call(answer)
            
            if not tool_call['found']:
                return {
                    'answer': answer,
                    'history': history,
                    'sources': response.get('sources', []),
                    'error': False
                }
            
            tool_result = self._execute_tool(tool_call['tool'], tool_call['args'])
            
            history.append({
                'iteration': iteration + 1,
                'tool': tool_call['tool'],
                'args': tool_call['args'],
                'result': tool_result
            })
            
            final_query = f"Based on this tool result: {tool_result}\n\nAnswer the original question: {query}"
            final_response = self.rag_pipeline.query(final_query, use_rag=use_rag)
            
            return {
                'answer': final_response['answer'],
                'history': history,
                'sources': final_response.get('sources', []),
                'error': False
            }
        
        return {
            'answer': f"Reached maximum iterations ({self.max_iterations}) without completing the task.",
            'history': history,
            'error': True
        }

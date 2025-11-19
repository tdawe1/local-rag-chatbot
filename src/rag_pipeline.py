from typing import List, Dict, Tuple, Optional, Iterator
import ollama
import config
from .vectorstore import VectorStore
from .document_loader import Document
from .personas import get_persona

class ConversationMemory:
    def __init__(self, max_messages: int = 10):
        self.messages = []
        self.max_messages = max_messages
    
    def add_message(self, role: str, content: str):
        self.messages.append({'role': role, 'content': content})
        
        if len(self.messages) > self.max_messages * 2:
            self.messages = self.messages[-self.max_messages * 2:]
    
    def get_messages(self) -> List[Dict[str, str]]:
        return self.messages
    
    def clear(self):
        self.messages = []
    
    def get_formatted_history(self, max_turns: int = 5) -> str:
        recent_messages = self.messages[-(max_turns * 2):]
        
        formatted = []
        for msg in recent_messages:
            role = msg['role'].capitalize()
            formatted.append(f"{role}: {msg['content']}")
        
        return '\n'.join(formatted) if formatted else "No previous conversation."

class RAGPipeline:
    def __init__(
        self,
        model: str = None,
        vectorstore: VectorStore = None,
        persona: str = 'assistant',
        ollama_base_url: str = None
    ):
        self.model = model or config.DEFAULT_MODEL
        self.vectorstore = vectorstore
        self.memory = ConversationMemory()
        self.persona = get_persona(persona)
        self.ollama_base_url = ollama_base_url or config.OLLAMA_BASE_URL
        
        self.client = None
        try:
            self.client = ollama.Client(host=self.ollama_base_url)
        except Exception as e:
            print(f"Warning: Could not connect to Ollama at {self.ollama_base_url}: {e}")
    
    def _check_ollama_connection(self) -> bool:
        if self.client is None:
            return False
        
        try:
            self.client.list()
            return True
        except Exception:
            return False
    
    def _format_context(self, results: List[Tuple[Document, float]]) -> str:
        if not results:
            return "No relevant context found."
        
        context_parts = []
        for i, (doc, score) in enumerate(results, 1):
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', '')
            page_info = f" (Page {page})" if page else ""
            
            context_parts.append(
                f"[{i}] Source: {source}{page_info}\n{doc.page_content}\n"
            )
        
        return '\n'.join(context_parts)
    
    def _create_prompt(self, query: str, context: str, chat_history: str) -> str:
        prompt_template = f"""You are a helpful AI assistant with access to relevant context.

Context from documents:
{context}

Conversation history:
{chat_history}

User question: {query}

Provide a detailed answer based on the context. If you reference information from the context, cite the source using [Source: filename]."""
        
        return prompt_template
    
    def query(self, question: str, use_rag: bool = True, k: int = None) -> Dict:
        k = k or config.TOP_K_RESULTS
        
        context = ""
        sources = []
        
        if use_rag and self.vectorstore and self.vectorstore.get_document_count() > 0:
            results = self.vectorstore.similarity_search(question, k=k)
            context = self._format_context(results)
            sources = [
                {
                    'source': doc.metadata.get('source', 'Unknown'),
                    'page': doc.metadata.get('page'),
                    'score': score,
                    'content': doc.page_content[:200] + '...' if len(doc.page_content) > 200 else doc.page_content
                }
                for doc, score in results
            ]
        
        if not self._check_ollama_connection():
            return {
                'answer': 'Error: Cannot connect to Ollama. Please ensure Ollama is running at ' + self.ollama_base_url,
                'sources': sources,
                'error': True
            }
        
        chat_history = self.memory.get_formatted_history()
        
        if use_rag and context:
            prompt = self._create_prompt(question, context, chat_history)
        else:
            prompt = question
        
        messages = [
            {'role': 'system', 'content': self.persona.system_prompt},
            {'role': 'user', 'content': prompt}
        ]
        
        try:
            if self.client is None:
                raise ConnectionError("Ollama client is not initialized")
            
            response = self.client.chat(
                model=self.model,
                messages=messages
            )
            
            answer = response['message']['content']
            
            self.memory.add_message('user', question)
            self.memory.add_message('assistant', answer)
            
            return {
                'answer': answer,
                'sources': sources,
                'error': False
            }
        
        except Exception as e:
            return {
                'answer': f'Error generating response: {str(e)}. Please ensure Ollama is installed and running at {self.ollama_base_url}',
                'sources': sources,
                'error': True
            }
    
    def stream_query(self, question: str, use_rag: bool = True, k: int = None) -> Iterator[Dict]:
        if not self._check_ollama_connection():
            yield {
                'token': 'Error: Cannot connect to Ollama. Please ensure Ollama is running at ' + self.ollama_base_url,
                'sources': [],
                'done': True,
                'error': True
            }
            return
        
        k = k or config.TOP_K_RESULTS
        
        context = ""
        sources = []
        
        if use_rag and self.vectorstore and self.vectorstore.get_document_count() > 0:
            results = self.vectorstore.similarity_search(question, k=k)
            context = self._format_context(results)
            sources = [
                {
                    'source': doc.metadata.get('source', 'Unknown'),
                    'page': doc.metadata.get('page'),
                    'score': score,
                    'content': doc.page_content[:200] + '...' if len(doc.page_content) > 200 else doc.page_content
                }
                for doc, score in results
            ]
        
        yield {'sources': sources, 'done': False}
        
        chat_history = self.memory.get_formatted_history()
        
        if use_rag and context:
            prompt = self._create_prompt(question, context, chat_history)
        else:
            prompt = question
        
        messages = [
            {'role': 'system', 'content': self.persona.system_prompt},
            {'role': 'user', 'content': prompt}
        ]
        
        try:
            if self.client is None:
                raise ConnectionError("Ollama client is not initialized")
            
            full_response = ""
            
            stream = self.client.chat(
                model=self.model,
                messages=messages,
                stream=True
            )
            
            for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    token = chunk['message']['content']
                    full_response += token
                    yield {'token': token, 'done': False, 'error': False}
            
            self.memory.add_message('user', question)
            self.memory.add_message('assistant', full_response)
            
            yield {'done': True, 'error': False}
        
        except Exception as e:
            yield {
                'token': f'Error: {str(e)}. Please ensure Ollama is installed and running at {self.ollama_base_url}',
                'done': True,
                'error': True
            }
    
    def clear_memory(self):
        self.memory.clear()
    
    def set_model(self, model: str):
        self.model = model
    
    def set_persona(self, persona_name: str):
        self.persona = get_persona(persona_name)
        self.clear_memory()

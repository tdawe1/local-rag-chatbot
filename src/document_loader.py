import os
from typing import List, Dict
from pathlib import Path
import re

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

class Document:
    def __init__(self, content: str, metadata: Dict = None):
        self.page_content = content
        self.metadata = metadata or {}

class DocumentLoader:
    @staticmethod
    def load_pdf(file_path: str) -> List[Document]:
        if PdfReader is None:
            raise ImportError("pypdf not installed. Install with: pip install pypdf")
        
        documents = []
        try:
            reader = PdfReader(file_path)
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text.strip():
                    documents.append(Document(
                        content=text,
                        metadata={
                            'source': file_path,
                            'page': page_num + 1,
                            'type': 'pdf'
                        }
                    ))
        except Exception as e:
            raise Exception(f"Error loading PDF {file_path}: {str(e)}")
        
        return documents
    
    @staticmethod
    def load_text(file_path: str) -> List[Document]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return [Document(
                content=content,
                metadata={
                    'source': file_path,
                    'type': 'text'
                }
            )]
        except Exception as e:
            raise Exception(f"Error loading text file {file_path}: {str(e)}")
    
    @staticmethod
    def load_markdown(file_path: str) -> List[Document]:
        return DocumentLoader.load_text(file_path)
    
    @staticmethod
    def load_html(file_path: str) -> List[Document]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            text = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()
            
            return [Document(
                content=text,
                metadata={
                    'source': file_path,
                    'type': 'html'
                }
            )]
        except Exception as e:
            raise Exception(f"Error loading HTML file {file_path}: {str(e)}")
    
    @staticmethod
    def load_document(file_path: str) -> List[Document]:
        ext = Path(file_path).suffix.lower()
        
        loaders = {
            '.pdf': DocumentLoader.load_pdf,
            '.txt': DocumentLoader.load_text,
            '.md': DocumentLoader.load_markdown,
            '.markdown': DocumentLoader.load_markdown,
            '.html': DocumentLoader.load_html,
            '.htm': DocumentLoader.load_html,
        }
        
        loader = loaders.get(ext)
        if loader:
            return loader(file_path)
        else:
            return DocumentLoader.load_text(file_path)
    
    @staticmethod
    def load_directory(directory: str, recursive: bool = True) -> List[Document]:
        documents = []
        path = Path(directory)
        
        if not path.exists():
            raise ValueError(f"Directory {directory} does not exist")
        
        pattern = '**/*' if recursive else '*'
        for file_path in path.glob(pattern):
            if file_path.is_file():
                try:
                    docs = DocumentLoader.load_document(str(file_path))
                    documents.extend(docs)
                except Exception as e:
                    print(f"Warning: Could not load {file_path}: {str(e)}")
        
        return documents

class TextSplitter:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text: str) -> List[str]:
        chunks = []
        words = text.split()
        
        if not words:
            return chunks
        
        current_chunk = []
        current_length = 0
        
        for word in words:
            word_length = len(word) + 1
            
            if current_length + word_length > self.chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                
                overlap_words = current_chunk[-self.chunk_overlap:] if len(current_chunk) > self.chunk_overlap else current_chunk
                current_chunk = overlap_words.copy()
                current_length = sum(len(w) + 1 for w in current_chunk)
            
            current_chunk.append(word)
            current_length += word_length
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        split_docs = []
        
        for doc in documents:
            chunks = self.split_text(doc.page_content)
            
            for i, chunk in enumerate(chunks):
                metadata = doc.metadata.copy()
                metadata['chunk'] = i
                split_docs.append(Document(
                    content=chunk,
                    metadata=metadata
                ))
        
        return split_docs

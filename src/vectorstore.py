import os
import pickle
from typing import List, Tuple, Dict
import numpy as np

try:
    import faiss
except ImportError:
    faiss = None

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

from .document_loader import Document
import config

class VectorStore:
    def __init__(self, embedding_model: str = None):
        if SentenceTransformer is None:
            raise ImportError("sentence-transformers not installed")
        if faiss is None:
            raise ImportError("faiss-cpu not installed")
        
        self.embedding_model_name = embedding_model or config.EMBEDDING_MODEL
        self.model = SentenceTransformer(self.embedding_model_name)
        self.index = None
        self.documents = []
        self.dimension = None
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return np.array(embeddings).astype('float32')
    
    def add_documents(self, documents: List[Document]):
        if not documents:
            return
        
        texts = [doc.page_content for doc in documents]
        embeddings = self.embed_texts(texts)
        
        if self.index is None:
            self.dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(self.dimension)
        
        self.index.add(embeddings)
        self.documents.extend(documents)
    
    def similarity_search(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        if self.index is None or self.index.ntotal == 0:
            return []
        
        query_embedding = self.embed_texts([query])
        
        k = min(k, self.index.ntotal)
        
        distances, indices = self.index.search(query_embedding, k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                results.append((self.documents[idx], float(dist)))
        
        return results
    
    def save(self, directory: str, name: str = "index"):
        os.makedirs(directory, exist_ok=True)
        
        if self.index is not None:
            faiss.write_index(self.index, os.path.join(directory, f"{name}.faiss"))
        
        with open(os.path.join(directory, f"{name}.pkl"), 'wb') as f:
            pickle.dump({
                'documents': self.documents,
                'embedding_model': self.embedding_model_name,
                'dimension': self.dimension
            }, f)
    
    def load(self, directory: str, name: str = "index"):
        index_path = os.path.join(directory, f"{name}.faiss")
        pkl_path = os.path.join(directory, f"{name}.pkl")
        
        if not os.path.exists(index_path) or not os.path.exists(pkl_path):
            raise FileNotFoundError(f"Index files not found in {directory}")
        
        self.index = faiss.read_index(index_path)
        
        with open(pkl_path, 'rb') as f:
            data = pickle.load(f)
            self.documents = data['documents']
            self.embedding_model_name = data['embedding_model']
            self.dimension = data['dimension']
    
    def clear(self):
        self.index = None
        self.documents = []
        self.dimension = None
    
    def get_document_count(self) -> int:
        return len(self.documents)

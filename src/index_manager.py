import os
import json
from pathlib import Path
from typing import List, Dict
from .vectorstore import VectorStore
from .document_loader import DocumentLoader, TextSplitter
import config

class IndexManager:
    def __init__(self, indexes_dir: str = "data/indexes"):
        self.indexes_dir = indexes_dir
        self.metadata_file = os.path.join(indexes_dir, "metadata.json")
        os.makedirs(indexes_dir, exist_ok=True)
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict:
        if os.path.exists(self.metadata_file):
            try:
                with open(self.metadata_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_metadata(self):
        try:
            with open(self.metadata_file, 'w') as f:
                json.dump(self.metadata, f, indent=2)
        except Exception as e:
            print(f"Error saving metadata: {e}")
    
    def create_index(
        self,
        name: str,
        documents_path: str,
        description: str = "",
        recursive: bool = True
    ) -> Dict:
        if name in self.metadata:
            return {
                'success': False,
                'message': f"Index '{name}' already exists. Delete it first or use a different name."
            }
        
        try:
            loader = DocumentLoader()
            
            if os.path.isfile(documents_path):
                documents = loader.load_document(documents_path)
            elif os.path.isdir(documents_path):
                documents = loader.load_directory(documents_path, recursive=recursive)
            else:
                return {
                    'success': False,
                    'message': f"Path '{documents_path}' does not exist"
                }
            
            if not documents:
                return {
                    'success': False,
                    'message': "No documents found to index"
                }
            
            splitter = TextSplitter(
                chunk_size=config.CHUNK_SIZE,
                chunk_overlap=config.CHUNK_OVERLAP
            )
            split_docs = splitter.split_documents(documents)
            
            vectorstore = VectorStore()
            vectorstore.add_documents(split_docs)
            
            index_path = os.path.join(self.indexes_dir, name)
            os.makedirs(index_path, exist_ok=True)
            vectorstore.save(index_path, name="index")
            
            self.metadata[name] = {
                'description': description,
                'source_path': documents_path,
                'document_count': len(documents),
                'chunk_count': len(split_docs),
                'index_path': index_path
            }
            self._save_metadata()
            
            return {
                'success': True,
                'message': f"Created index '{name}' with {len(documents)} documents ({len(split_docs)} chunks)",
                'metadata': self.metadata[name]
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f"Error creating index: {str(e)}"
            }
    
    def load_index(self, name: str) -> VectorStore:
        if name not in self.metadata:
            raise ValueError(f"Index '{name}' not found. Available indexes: {list(self.metadata.keys())}")
        
        index_path = self.metadata[name]['index_path']
        
        vectorstore = VectorStore()
        vectorstore.load(index_path, name="index")
        
        return vectorstore
    
    def delete_index(self, name: str) -> Dict:
        if name not in self.metadata:
            return {
                'success': False,
                'message': f"Index '{name}' not found"
            }
        
        try:
            index_path = self.metadata[name]['index_path']
            
            if os.path.exists(index_path):
                import shutil
                shutil.rmtree(index_path)
            
            del self.metadata[name]
            self._save_metadata()
            
            return {
                'success': True,
                'message': f"Deleted index '{name}'"
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f"Error deleting index: {str(e)}"
            }
    
    def list_indexes(self) -> List[Dict]:
        return [
            {
                'name': name,
                **metadata
            }
            for name, metadata in self.metadata.items()
        ]
    
    def get_index_info(self, name: str) -> Dict:
        if name not in self.metadata:
            return {
                'success': False,
                'message': f"Index '{name}' not found"
            }
        
        return {
            'success': True,
            'name': name,
            **self.metadata[name]
        }

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Manage document indexes')
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    create_parser = subparsers.add_parser('create', help='Create a new index')
    create_parser.add_argument('--name', required=True, help='Index name')
    create_parser.add_argument('--path', required=True, help='Path to documents')
    create_parser.add_argument('--description', default='', help='Index description')
    
    subparsers.add_parser('list', help='List all indexes')
    
    delete_parser = subparsers.add_parser('delete', help='Delete an index')
    delete_parser.add_argument('--name', required=True, help='Index name')
    
    info_parser = subparsers.add_parser('info', help='Get index information')
    info_parser.add_argument('--name', required=True, help='Index name')
    
    args = parser.parse_args()
    
    manager = IndexManager()
    
    if args.command == 'create':
        result = manager.create_index(args.name, args.path, args.description)
        print(result['message'])
    
    elif args.command == 'list':
        indexes = manager.list_indexes()
        if indexes:
            print("\nAvailable indexes:")
            for idx in indexes:
                print(f"\n  Name: {idx['name']}")
                print(f"  Description: {idx['description']}")
                print(f"  Documents: {idx['document_count']} ({idx['chunk_count']} chunks)")
                print(f"  Source: {idx['source_path']}")
        else:
            print("No indexes found.")
    
    elif args.command == 'delete':
        result = manager.delete_index(args.name)
        print(result['message'])
    
    elif args.command == 'info':
        result = manager.get_index_info(args.name)
        if result['success']:
            print(f"\nIndex: {result['name']}")
            print(f"Description: {result['description']}")
            print(f"Documents: {result['document_count']} ({result['chunk_count']} chunks)")
            print(f"Source: {result['source_path']}")
        else:
            print(result['message'])
    
    else:
        parser.print_help()

if __name__ == '__main__':
    main()

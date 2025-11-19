#!/usr/bin/env python3

import argparse
import sys
import config
from src.rag_pipeline import RAGPipeline
from src.vectorstore import VectorStore
from src.document_loader import DocumentLoader, TextSplitter
from src.personas import list_personas

def main():
    parser = argparse.ArgumentParser(description='Local RAG Chatbot CLI')
    parser.add_argument('--model', default=config.DEFAULT_MODEL, help='Ollama model to use')
    parser.add_argument('--persona', default='assistant', help='Persona to use')
    parser.add_argument('--documents', help='Path to documents to index')
    parser.add_argument('--no-rag', action='store_true', help='Disable RAG')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Local RAG Chatbot - CLI Mode")
    print("=" * 60)
    print(f"Model: {args.model}")
    print(f"Persona: {args.persona}")
    print(f"RAG: {'Disabled' if args.no_rag else 'Enabled'}")
    print("=" * 60)
    
    vectorstore = None
    
    if args.documents and not args.no_rag:
        print(f"\nLoading documents from: {args.documents}")
        try:
            loader = DocumentLoader()
            documents = loader.load_directory(args.documents)
            print(f"Loaded {len(documents)} documents")
            
            splitter = TextSplitter(
                chunk_size=config.CHUNK_SIZE,
                chunk_overlap=config.CHUNK_OVERLAP
            )
            split_docs = splitter.split_documents(documents)
            print(f"Split into {len(split_docs)} chunks")
            
            vectorstore = VectorStore()
            vectorstore.add_documents(split_docs)
            print("Documents indexed successfully!\n")
        
        except Exception as e:
            print(f"Error loading documents: {e}")
            print("Continuing without RAG...\n")
    
    rag = RAGPipeline(
        model=args.model,
        vectorstore=vectorstore,
        persona=args.persona
    )
    
    print("\nAvailable commands:")
    print("  /help     - Show this help")
    print("  /clear    - Clear conversation history")
    print("  /persona  - List available personas")
    print("  /quit     - Exit the chatbot")
    print("\nType your message and press Enter. Use Ctrl+C or /quit to exit.\n")
    
    try:
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input == '/quit':
                    print("Goodbye!")
                    break
                
                if user_input == '/help':
                    print("\nCommands:")
                    print("  /help     - Show this help")
                    print("  /clear    - Clear conversation history")
                    print("  /persona  - List available personas")
                    print("  /quit     - Exit the chatbot\n")
                    continue
                
                if user_input == '/clear':
                    rag.clear_memory()
                    print("Conversation history cleared.\n")
                    continue
                
                if user_input == '/persona':
                    personas = list_personas()
                    print("\nAvailable personas:")
                    for name, desc in personas.items():
                        print(f"  {name}: {desc}")
                    print()
                    continue
                
                print("\nAssistant: ", end="", flush=True)
                
                full_response = ""
                for chunk in rag.stream_query(user_input, use_rag=not args.no_rag):
                    if chunk.get('error'):
                        print(f"\nError: {chunk.get('token', 'Unknown error')}")
                        break
                    
                    if 'token' in chunk:
                        print(chunk['token'], end="", flush=True)
                        full_response += chunk['token']
                    
                    if chunk.get('done'):
                        print("\n")
                        
                        if chunk.get('sources'):
                            print("\nSources:")
                            for i, source in enumerate(chunk['sources'], 1):
                                print(f"  [{i}] {source['source']}")
                        print()
                        break
            
            except KeyboardInterrupt:
                print("\n\nUse /quit to exit.\n")
                continue
    
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

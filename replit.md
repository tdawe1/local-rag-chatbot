# Local RAG Chatbot

## Overview

A privacy-first, fully local RAG (Retrieval-Augmented Generation) chatbot that runs entirely offline. The system combines document retrieval with conversational AI to provide context-aware responses while maintaining complete data privacy. All processing happens locally using Ollama for LLM inference, FAISS for vector storage, and Streamlit for the web interface.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Design Pattern

The application follows a modular RAG (Retrieval-Augmented Generation) architecture with clear separation of concerns:

**RAG Pipeline** (`src/rag_pipeline.py`)
- Orchestrates the query-response flow
- Manages conversation memory (last 10 message pairs)
- Retrieves relevant context from vector store
- Streams responses from local LLM
- Supports multiple AI personas (assistant, coder, researcher, teacher, creative)

**Vector Storage** (`src/vectorstore.py`)
- FAISS-based similarity search using L2 distance
- sentence-transformers (all-MiniLM-L6-v2) for embeddings
- In-memory index with persistence capabilities
- Returns top-k most relevant document chunks

**Document Processing** (`src/document_loader.py`)
- Multi-format support: PDF, TXT, MD, HTML
- Text chunking with configurable overlap (default: 500 chars, 50 overlap)
- Metadata preservation for source tracking

**Agent System** (`src/agent.py`)
- ReAct-style reasoning for tool usage
- Parses natural language for tool invocation patterns
- Executes tools safely with error handling
- Maximum iteration limit to prevent infinite loops

**Tool Framework** (`src/tools.py`)
- Calculator: Safe mathematical expression evaluation using AST
- File search: Directory traversal with pattern matching
- Shell commands: Sandboxed execution with whitelist (disabled by default)

### Frontend Architecture

**Streamlit UI** (`app.py`)
- Session state management for chat history and pipeline instances
- Real-time streaming responses
- File upload and processing
- Index management interface
- Settings sidebar for model/persona selection

**UI Components** (`src/ui_components.py`)
- Reusable rendering functions
- Sidebar configuration panel
- Message display helpers
- Error/success notifications

### LLM Integration

**Ollama Client**
- Local inference endpoint (default: localhost:11434)
- Streaming token generation
- Model switching without restart
- Supported models: llama3:8b, mistral:7b, llama3:70b

**Conversation Memory**
- ConversationBufferMemory pattern
- Rolling window of recent messages
- Context injection into prompts

### Security Model

**Safety Guards** (`src/safety.py`)
- Command validation with whitelist
- Input sanitization (max 10k chars)
- Shell injection prevention
- Subprocess timeout enforcement
- No dangerous characters or command chaining

### Data Persistence

**Index Manager** (`src/index_manager.py`)
- Multiple named indexes support
- JSON metadata storage (data/indexes/metadata.json)
- FAISS index serialization with pickle
- Index creation from files or directories

**Storage Structure**
```
data/
  indexes/
    metadata.json          # Index registry
    <index_name>/
      faiss.index         # Vector embeddings
      documents.pkl       # Document metadata
  documents/              # Default upload location
```

### Configuration Management

**Centralized Config** (`config.py`)
- Model defaults and options
- Chunk size and overlap settings
- Embedding model specification
- Tool safety settings
- UI customization

## External Dependencies

### Required Services

**Ollama** (Local LLM Runtime)
- Must be installed and running locally
- Default endpoint: http://localhost:11434
- No authentication required for local use
- Models must be pulled before use (ollama pull llama3:8b)

### Python Packages

**LLM Orchestration**
- langchain >= 0.1.0: Core framework
- langchain-community >= 0.0.20: Community integrations
- ollama >= 0.1.6: Python client for Ollama

**Vector Storage & Embeddings**
- faiss-cpu >= 1.7.4: Vector similarity search
- sentence-transformers >= 2.2.2: Embedding generation
- tiktoken >= 0.5.0: Token counting
- rank-bm25 >= 0.2.2: BM25 ranking (optional)

**Document Processing**
- pypdf >= 3.17.0: PDF parsing

**Web Interface**
- streamlit >= 1.30.0: Web UI framework

**Optional Features**
- pyttsx3 >= 2.90: Text-to-speech
- SpeechRecognition >= 3.10.0: Voice input
- chromadb >= 0.4.22: Alternative vector store (not actively used)

**Utilities**
- python-dotenv >= 1.0.0: Environment variables

### File System Dependencies

- Read/write access to `data/` directory for indexes
- Temporary file storage for uploads
- No external database required

### Network Dependencies

- Ollama API (localhost only)
- No external API calls
- No telemetry or analytics
- Completely offline operation after initial setup
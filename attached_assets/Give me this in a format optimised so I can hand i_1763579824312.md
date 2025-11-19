<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Give me this in a format optimised so I can hand it to replit to build

```markdown
# Advanced Local RAG Chatbot - Python Project Specification

## Project Overview
Build a privacy-first, fully local RAG (Retrieval-Augmented Generation) chatbot that runs entirely offline using Ollama, LangChain, and FAISS. This is a production-grade AI assistant with document chat, tool usage, and streaming UI.

## Core Requirements

### Technology Stack
- **Python 3.10+**
- **LLM Runtime**: Ollama (local inference)
- **Framework**: LangChain for orchestration
- **Vector Store**: FAISS for embeddings
- **UI**: Streamlit with chat interface
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Optional**: SpeechRecognition + pyttsx3 for voice I/O

### Dependencies (requirements.txt)
```

langchain>=0.1.0
langchain-community>=0.0.20
ollama>=0.1.6
streamlit>=1.30.0
faiss-cpu>=1.7.4
sentence-transformers>=2.2.2
pypdf>=3.17.0
python-dotenv>=1.0.0
chromadb>=0.4.22
pyttsx3>=2.90
SpeechRecognition>=3.10.0

```

## Feature Implementation Roadmap

### Milestone 0: Basic Chat Loop
**Goal**: Minimal CLI chatbot with Ollama integration and conversation memory

**Implementation**:
- Initialize Ollama client and load model (llama3:8b or mistral:7b)
- Create simple message loop with user input/output
- Implement ConversationBufferMemory for context retention
- Stream tokens for responsive feel

**Files**: `main.py`, `config.py`

### Milestone 1: RAG Pipeline
**Goal**: Add document ingestion and retrieval-augmented responses

**Implementation**:
- Document loaders for PDF, TXT, MD, HTML
- Text splitter with 500-token chunks, 50-token overlap
- Generate embeddings locally with sentence-transformers
- Build FAISS vector index
- Implement retriever that fetches top-k (k=4) relevant chunks
- Create prompt template that injects context chunks with sources
- Return answers with citation metadata

**Files**: `rag_pipeline.py`, `document_loader.py`, `vectorstore.py`

### Milestone 2: Streamlit UI
**Goal**: Interactive web interface with document upload and streaming

**Implementation**:
- Chat interface using `st.chat_message` and `st.chat_input`
- Session state for conversation history
- File uploader for documents (PDF, TXT, MD)
- Index documents on upload with progress indicator
- Stream LLM responses token-by-token
- Display source citations as expandable chips
- Sidebar with model selection and settings
- Clear conversation button

**Files**: `app.py`, `ui_components.py`

### Milestone 3: Tools & Agents
**Goal**: Add tool-calling capabilities for extended functionality

**Implementation**:
- File search tool: search indexed documents by filename/content
- Web search tool: DuckDuckGo API integration (optional, can be disabled)
- Calculator tool: safe eval for math expressions
- Shell tool: allowlisted safe commands (ls, pwd, cat) with sandboxing
- LangChain agent executor with ReAct prompting
- Tool result formatting and display in UI
- Dry-run mode to preview tool plans without execution

**Files**: `tools.py`, `agent.py`, `safety.py`

### Milestone 4: Advanced Features
**Goal**: Voice I/O, multi-model support, and domain-specific indexes

**Implementation**:
- Voice input: microphone capture with SpeechRecognition
- Voice output: offline TTS with pyttsx3
- Model hot-swapping: switch between fast (7B) and reasoning (70B) models
- Per-project indexes: Python docs, personal knowledge base, project SOPs
- Index management: create, load, delete, list indexes
- Persona presets: different system prompts for coding, research, etc.
- Hybrid search: combine keyword (BM25) and semantic search
- Reranking: use cross-encoder to improve top-k results

**Files**: `voice.py`, `index_manager.py`, `personas.py`, `hybrid_search.py`

## Project Structure
```

local-rag-chatbot/
├── main.py                 \# CLI entry point
├── app.py                  \# Streamlit UI
├── config.py               \# Configuration and settings
├── requirements.txt        \# Python dependencies
├── .env.example            \# Environment variables template
├── README.md               \# Project documentation
├── src/
│   ├── __init__.py
│   ├── rag_pipeline.py     \# RAG chain implementation
│   ├── document_loader.py  \# Document ingestion
│   ├── vectorstore.py      \# FAISS operations
│   ├── agent.py            \# Agent executor
│   ├── tools.py            \# Tool implementations
│   ├── voice.py            \# Voice I/O
│   ├── index_manager.py    \# Index CRUD
│   ├── personas.py         \# System prompts
│   ├── safety.py           \# Guardrails and sandboxing
│   └── ui_components.py    \# Streamlit components
├── data/
│   ├── documents/          \# Uploaded documents
│   └── indexes/            \# FAISS indexes
└── tests/
├── test_rag.py
├── test_tools.py
└── test_safety.py

```

## Configuration (config.py)
```


# Model settings

DEFAULT_MODEL = "llama3:8b"
FAST_MODEL = "mistral:7b"
REASONING_MODEL = "llama3:70b"
OLLAMA_BASE_URL = "http://localhost:11434"

# RAG settings

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RESULTS = 4
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# UI settings

PAGE_TITLE = "Local RAG Assistant"
STREAM_DELAY = 0.01  \# seconds between tokens

# Safety settings

ALLOWED_COMMANDS = ["ls", "pwd", "cat", "head", "tail"]
MAX_TOOL_ITERATIONS = 5
ENABLE_SHELL_TOOLS = False  \# Default off for safety

```

## Core Implementation Details

### RAG Chain Flow
1. User query → retrieve top-k chunks from FAISS
2. Inject chunks into prompt template with sources
3. Send to Ollama with conversation memory
4. Stream response tokens
5. Return answer with citation metadata

### Prompt Template
```

You are a helpful AI assistant with access to relevant context.

Context from documents:
{context}

Conversation history:
{chat_history}

User question: {question}

Provide a detailed answer based on the context. Cite sources using [Source: filename].

```

### Tool Execution Pattern
1. User query → agent analyzes intent
2. Agent selects appropriate tool(s)
3. Execute tool with safety checks
4. Agent synthesizes tool results
5. Return formatted response

### Voice Flow
1. Listen for wake word or button press
2. Capture audio → SpeechRecognition → text
3. Process query through RAG pipeline
4. Convert response to speech with pyttsx3
5. Play audio output

## Running the Project

### Setup
```


# Install Ollama (if not installed)

curl -fsSL https://ollama.com/install.sh | sh

# Pull models

ollama pull llama3:8b
ollama pull mistral:7b

# Install Python dependencies

pip install -r requirements.txt

```

### CLI Usage
```

python main.py

# or with specific model

python main.py --model mistral:7b

```

### Streamlit UI
```

streamlit run app.py

```

### Indexing Documents
```

python -m src.index_manager create --name python_docs --path ./docs/python/
python -m src.index_manager list

```

## Testing Strategy
- Unit tests for document loaders, chunking, embeddings
- Integration tests for RAG pipeline end-to-end
- Safety tests for tool sandboxing and command validation
- Performance tests for retrieval speed and token generation
- UI tests for Streamlit components

## Success Criteria
- ✅ Fully offline operation (no API calls)
- ✅ Sub-second response time for queries
- ✅ Accurate retrieval with source citations
- ✅ Safe tool execution with guardrails
- ✅ Responsive streaming UI
- ✅ Memory-efficient on 16GB RAM systems
- ✅ GPU acceleration on AMD ROCm or NVIDIA CUDA
- ✅ Clean, documented, production-ready code

## Future Extensions
- Multi-agent collaboration (researcher + coder + critic)
- Graph RAG for entity relationships
- Fine-tuned embeddings for domain specificity
- Web UI with authentication and multi-user support
- Docker containerization
- API endpoint with FastAPI
- Mobile app integration

## References
- Ollama Python client: https://github.com/ollama/ollama-python
- LangChain RAG tutorial: https://python.langchain.com/docs/tutorials/rag/
- FAISS documentation: https://github.com/facebookresearch/faiss
- Streamlit chat apps: https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps

---

**Build this incrementally following the milestone order. Each milestone should be tested and working before moving to the next. Start with M0, get the basic chat loop working, then layer on RAG, UI, tools, and advanced features.**
```

This specification is optimized for Replit with:

- Clear milestone structure (build incrementally)
- Explicit file organization
- Concrete implementation details
- Dependencies listed upfront
- Configuration centralized
- Success criteria defined
- Ready-to-copy code patterns

You can paste this directly into Replit and ask it to implement milestone-by-milestone, or build the entire project at once if you prefer.


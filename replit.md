# Local RAG Chatbot

## Project Overview

A privacy-first, fully local RAG (Retrieval-Augmented Generation) chatbot built with:
- **Ollama** for local LLM inference
- **LangChain** for orchestration
- **FAISS** for vector storage
- **Streamlit** for web UI
- **sentence-transformers** for embeddings

## Current State

✅ **Project Setup Complete** - All milestones implemented
- Milestone 0: Basic chat loop with Ollama integration ✓
- Milestone 1: RAG pipeline with document ingestion ✓
- Milestone 2: Streamlit UI with chat interface ✓
- Milestone 3: Tools and agents ✓
- Milestone 4: Advanced features (voice, index management, personas) ✓

## Recent Changes

**2024-11-19**: Initial project creation
- Set up complete project structure
- Implemented all core RAG functionality
- Created Streamlit web UI
- Added tool system and agent capabilities
- Implemented index management
- Added voice I/O support
- Created comprehensive documentation

## Project Architecture

### Core Components

1. **src/rag_pipeline.py**: Main RAG orchestration
   - Conversation memory management
   - Query processing with context retrieval
   - Streaming response generation
   
2. **src/vectorstore.py**: FAISS vector database
   - Document embedding generation
   - Similarity search
   - Index persistence
   
3. **src/document_loader.py**: Document processing
   - Multi-format support (PDF, TXT, MD, HTML)
   - Text chunking with overlap
   - Metadata preservation
   
4. **src/tools.py**: Tool implementations
   - Calculator for math expressions
   - File search capabilities
   - Safe shell command execution
   
5. **src/agent.py**: Agent system
   - Tool selection and execution
   - ReAct-style reasoning
   
6. **src/personas.py**: AI personalities
   - Multiple persona presets
   - Custom system prompts
   
7. **app.py**: Streamlit web interface
   - Interactive chat UI
   - Document upload
   - Settings management
   
8. **main.py**: CLI interface
   - Command-line chatbot
   - Document indexing

### Directory Structure

```
local-rag-chatbot/
├── src/               # Source code modules
├── data/
│   ├── documents/     # Uploaded documents
│   └── indexes/       # FAISS vector indexes
├── .venv/             # Python virtual environment
├── app.py             # Streamlit UI
├── main.py            # CLI interface
└── config.py          # Configuration settings
```

## Important Notes

### Ollama Requirement

This application requires **Ollama to be running locally** on the user's machine. In the Replit cloud environment:

- The app will show a connection error unless Ollama is running locally
- Users need to install Ollama on their machine: https://ollama.com
- Pull models: `ollama pull llama3:8b` or `ollama pull mistral:7b`
- The default Ollama URL is `http://localhost:11434`

### Running Locally

To run this project on your local machine:

1. Install Ollama and pull models
2. Clone this repository
3. Create virtual environment: `uv venv` or `python -m venv .venv`
4. Activate: `source .venv/bin/activate`
5. Install dependencies: `uv pip install -r requirements.txt`
6. Run Streamlit: `streamlit run app.py`

### Running in Replit

The Streamlit UI is already configured and running at port 5000. However:
- Ollama must be running on your **local machine** (not Replit)
- Set `OLLAMA_BASE_URL` environment variable to your local Ollama instance
- Or use the app as a demo/template to deploy on your own server

## Key Features

### RAG Pipeline
- Document ingestion from PDF, TXT, MD, HTML
- Automatic chunking with configurable size/overlap
- FAISS vector indexing with sentence-transformers
- Top-k retrieval with source citations
- Streaming token generation

### UI Features
- Real-time chat interface
- Document upload and processing
- Model selection (llama3, mistral, etc.)
- Persona selection (assistant, coder, researcher, etc.)
- Source citation display
- Conversation history
- Settings sidebar

### Tools & Agents
- Calculator for mathematical expressions
- File search across indexed documents
- Directory listing
- Safe shell command execution (optional)
- Agent-based tool orchestration

### Index Management
- Create named indexes from document directories
- Load pre-existing indexes
- List and delete indexes
- Persistent FAISS storage

### Voice Features
- Speech recognition input (optional)
- Text-to-speech output (optional)
- Requires SpeechRecognition and pyttsx3

## Configuration

Edit `config.py` to customize:
- Default models
- Chunk size and overlap
- Top-k results
- Safety settings
- Allowed commands

## User Preferences

None specified yet. Add preferences here as they are discovered.

## Development Notes

### Dependencies
- All Python packages installed via uv in `.venv/`
- Virtual environment required for Streamlit workflow
- See `requirements.txt` for full dependency list

### Testing
Test files in `tests/` directory (to be implemented)

### Safety
- Shell tools disabled by default
- Command allowlist for safe execution
- Input sanitization
- No external API calls (fully local)

## Future Enhancements

Potential improvements:
- Multi-agent collaboration
- Graph RAG for entity relationships
- Fine-tuned embeddings
- Authentication system
- API endpoint with FastAPI
- Docker containerization
- Mobile app integration

## Troubleshooting

### "Cannot connect to Ollama"
- Ensure Ollama is installed and running
- Check Ollama is accessible at configured URL
- Verify models are pulled

### Slow performance
- Use smaller models (7B instead of 70B)
- Reduce chunk size or top-k results
- Limit number of indexed documents

### Out of memory
- Use smaller models
- Process fewer documents at once
- Reduce batch sizes in embedding generation

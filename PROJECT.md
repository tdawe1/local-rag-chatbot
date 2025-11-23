# Local RAG Chatbot - Project Documentation

## Project Overview

A privacy-first, fully local RAG (Retrieval-Augmented Generation) chatbot built with:
- **Ollama** for local LLM inference
- **LangChain** for orchestration
- **FAISS** for vector storage
- **Streamlit** for web UI
- **sentence-transformers** for embeddings

## Current State

✅ **Project Complete** - All core functionality implemented
- Basic chat loop with Ollama integration ✓
- RAG pipeline with document ingestion ✓
- Streamlit UI with chat interface ✓
- Tools and agents ✓
- Advanced features (voice, index management, personas) ✓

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
├── tests/             # Test files
├── app.py             # Streamlit UI
├── main.py            # CLI interface
├── config.py          # Configuration settings
└── requirements.txt   # Dependencies
```

## Installation Guide

### Prerequisites

1. **Install Ollama**
   ```bash
   # macOS / Linux
   curl -fsSL https://ollama.com/install.sh | sh
   
   # Windows - download installer from https://ollama.com/download
   ```

2. **Pull LLM Models**
   ```bash
   ollama pull llama3:8b
   ollama pull mistral:7b
   ```

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd local-rag-chatbot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   # Web UI
   streamlit run app.py
   
   # CLI
   python main.py
   ```

## Configuration

Edit `config.py` to customize:

```python
# Model settings
DEFAULT_MODEL = "llama3:8b"
FAST_MODEL = "mistral:7b"
REASONING_MODEL = "llama3:70b"

# RAG settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RESULTS = 4

# Safety settings
ENABLE_SHELL_TOOLS = False
ALLOWED_COMMANDS = ["ls", "pwd", "cat", "head", "tail"]
```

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

## Development

### Project Structure

The application follows a modular architecture:

- **Core RAG Logic**: `src/rag_pipeline.py`
- **Document Processing**: `src/document_loader.py`
- **Vector Storage**: `src/vectorstore.py`
- **Tool System**: `src/tools.py`, `src/agent.py`
- **UI Components**: `app.py`, `src/ui_components.py`
- **Safety**: `src/safety.py`

### Testing

Run tests using pytest:
```bash
pytest tests/
```

### Adding New Features

1. **New Tools**: Add functions in `src/tools.py`
2. **New Personas**: Edit `src/personas.py`
3. **New Document Types**: Extend `src/document_loader.py`

## Deployment Options

### Local Development
The application runs entirely locally by default. Ensure Ollama is running on the same machine.

### Server Deployment
1. Install Ollama on the server
2. Configure firewall rules for port access
3. Update `OLLAMA_BASE_URL` in config.py if needed
4. Deploy using your preferred method (systemd service, Docker, etc.)

### Docker Deployment
```dockerfile
# Example Dockerfile (create as needed)
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py"]
```

## Troubleshooting

### Common Issues

1. **"Cannot connect to Ollama"**
   - Ensure Ollama is installed and running
   - Check if accessible at `http://localhost:11434`
   - Verify models are pulled: `ollama list`

2. **Slow Performance**
   - Use smaller models (7B instead of 70B)
   - Reduce `CHUNK_SIZE` or `TOP_K_RESULTS`
   - Enable GPU acceleration if available

3. **Out of Memory**
   - Use smaller models
   - Process fewer documents at once
   - Reduce batch sizes in embedding generation

## Security Considerations

- All processing happens locally by default
- Shell tools are disabled by default for safety
- Input sanitization prevents injection attacks
- No external API calls unless explicitly configured

## Future Enhancements

Potential improvements to consider:
- Multi-agent collaboration
- Graph RAG for entity relationships
- Fine-tuned embeddings
- Authentication system
- API endpoint with FastAPI
- Advanced caching mechanisms
- Mobile application support

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Check the troubleshooting section above
- Review the Ollama documentation
- Open an issue in the project repository
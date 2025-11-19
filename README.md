# Local RAG Chatbot

A privacy-first, fully local RAG (Retrieval-Augmented Generation) chatbot that runs entirely offline using Ollama, LangChain, and FAISS. This is a production-grade AI assistant with document chat, tool usage, and streaming UI.

## Features

- 🔒 **Privacy-First**: All processing happens locally, no data sent to external APIs
- 📚 **Document Chat**: Upload and query PDF, TXT, MD, and HTML documents
- 🧠 **Multiple Personas**: Choose from different AI personalities (coder, researcher, teacher, etc.)
- 🔧 **Tool Usage**: Built-in tools for calculations, file search, and shell commands
- 💬 **Conversation Memory**: Maintains context across multiple turns
- ⚡ **Streaming Responses**: Real-time token-by-token output
- 📊 **Index Management**: Create and manage multiple document indexes
- 🎤 **Voice I/O**: Optional voice input and text-to-speech output

## Technology Stack

- **Python 3.10+**
- **LLM Runtime**: Ollama (local inference)
- **Framework**: LangChain for orchestration
- **Vector Store**: FAISS for embeddings
- **UI**: Streamlit with chat interface
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Optional**: SpeechRecognition + pyttsx3 for voice I/O

## Prerequisites

### Install Ollama

Ollama must be installed and running on your local machine.

```bash
# Install Ollama (macOS, Linux)
curl -fsSL https://ollama.com/install.sh | sh

# On Windows, download from https://ollama.com/download
```

### Pull Models

```bash
# Recommended models
ollama pull llama3:8b
ollama pull mistral:7b

# Optional larger models
ollama pull llama3:70b
```

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Verify Ollama is Running

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags
```

## Usage

### Streamlit Web UI (Recommended)

```bash
streamlit run app.py
```

Then open your browser to `http://localhost:8501`

**Features**:
- Interactive chat interface
- Document upload and processing
- Real-time streaming responses
- Source citations with expandable details
- Model and persona selection
- Conversation management

### CLI Mode

```bash
# Basic usage
python main.py

# With custom model
python main.py --model mistral:7b

# With documents
python main.py --documents ./data/documents

# With persona
python main.py --persona coder

# Without RAG
python main.py --no-rag
```

**Commands**:
- `/help` - Show available commands
- `/clear` - Clear conversation history
- `/persona` - List available personas
- `/quit` - Exit the chatbot

## Document Management

### Upload Documents (UI)

1. Open the Streamlit UI
2. Use the sidebar file uploader
3. Click "Process Uploaded Files"

### Create Named Indexes (CLI)

```bash
# Create an index from a directory
python -m src.index_manager create --name python_docs --path ./docs/python/ --description "Python documentation"

# List all indexes
python -m src.index_manager list

# Get index information
python -m src.index_manager info --name python_docs

# Delete an index
python -m src.index_manager delete --name python_docs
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

## Available Personas

- **assistant**: General purpose helper
- **coder**: Expert software engineer
- **researcher**: Research and analysis focused
- **teacher**: Educational and explanatory
- **creative**: Creative writing style

## Project Structure

```
local-rag-chatbot/
├── main.py                 # CLI entry point
├── app.py                  # Streamlit UI
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── src/
│   ├── rag_pipeline.py     # RAG chain implementation
│   ├── document_loader.py  # Document ingestion
│   ├── vectorstore.py      # FAISS operations
│   ├── agent.py            # Agent executor
│   ├── tools.py            # Tool implementations
│   ├── voice.py            # Voice I/O
│   ├── index_manager.py    # Index CRUD
│   ├── personas.py         # System prompts
│   ├── safety.py           # Guardrails
│   └── ui_components.py    # Streamlit components
├── data/
│   ├── documents/          # Uploaded documents
│   └── indexes/            # FAISS indexes
└── tests/                  # Test files
```

## Tools

The chatbot has access to several tools:

- **Calculator**: Evaluate math expressions
  - Example: "What is sqrt(144)?"
  
- **File Search**: Search indexed documents
  - Example: "Find files containing 'neural networks'"
  
- **List Files**: Browse directory contents
  - Example: "List files in data/documents"
  
- **Shell** (optional, disabled by default for safety)
  - Enable in config.py with `ENABLE_SHELL_TOOLS = True`

## Troubleshooting

### Ollama Connection Error

**Error**: "Cannot connect to Ollama"

**Solutions**:
1. Verify Ollama is running: `curl http://localhost:11434/api/tags`
2. Start Ollama: `ollama serve`
3. Check the base URL in config.py

### Out of Memory

**Error**: System runs out of memory

**Solutions**:
1. Use smaller models (7B instead of 70B)
2. Reduce `CHUNK_SIZE` in config.py
3. Limit number of documents indexed
4. Close other applications

### Slow Responses

**Solutions**:
1. Use faster models (mistral:7b)
2. Reduce `TOP_K_RESULTS` in config.py
3. Enable GPU acceleration if available
4. Index fewer documents

## Development

### Running Tests

```bash
pytest tests/
```

### Adding Custom Tools

1. Create a new function in `src/tools.py`
2. Register it in the `get_tools()` function
3. Add safety validation if needed

### Adding Custom Personas

1. Edit `src/personas.py`
2. Add a new entry to the `PERSONAS` dictionary
3. Restart the application

## Performance Tips

- **GPU Acceleration**: Ollama automatically uses GPU if available (CUDA/ROCm)
- **Model Selection**: Use 7B models for speed, 70B for quality
- **Chunk Size**: Smaller chunks = faster retrieval, larger chunks = better context
- **Top K**: Fewer results = faster responses, more results = better context

## Security

- Shell tools are **disabled by default**
- Only allowlisted commands can be executed
- Input sanitization prevents injection attacks
- All processing happens locally

## License

MIT License - feel free to use and modify

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## Support

For issues and questions:
- Check the troubleshooting section
- Review Ollama documentation
- Open an issue on GitHub

## References

- [Ollama](https://ollama.com/)
- [LangChain](https://python.langchain.com/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Streamlit](https://streamlit.io/)

---

**Built with ❤️ for privacy and local-first AI**

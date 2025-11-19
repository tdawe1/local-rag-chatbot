import os

DEFAULT_MODEL = "llama3:8b"
FAST_MODEL = "mistral:7b"
REASONING_MODEL = "llama3:70b"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RESULTS = 4
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

PAGE_TITLE = "Local RAG Assistant"
STREAM_DELAY = 0.01

ALLOWED_COMMANDS = ["ls", "pwd", "cat", "head", "tail"]
MAX_TOOL_ITERATIONS = 5
ENABLE_SHELL_TOOLS = False

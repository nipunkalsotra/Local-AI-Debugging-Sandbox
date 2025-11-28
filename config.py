# --- CONFIGURATION SETTINGS ---
# Use the fast 1.5b model for speed, or 7b for accuracy
MODEL_NAME = "qwen2.5-coder:b" 

# Execution limits
TIMEOUT_SECONDS = 5
MEMORY_LIMIT_MB = 512

# Loop limits
MAX_RETRIES = 3

# Local Ollama URL
OLLAMA_URL = "http://localhost:11434/api/generate"
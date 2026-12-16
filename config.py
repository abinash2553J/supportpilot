import os
from dotenv import load_dotenv

load_dotenv()

PROVIDERS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile",
        "key_env": "GROQ_API_KEY",
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "model": "qwen2.5:7b",
        "key_env": None,
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "model": "meta-llama/llama-3.3-70b-instruct:free",
        "key_env": "OPENROUTER_API_KEY",
    },
    "freellm": {
        "base_url": os.getenv("FREELLM_BASE_URL", "http://localhost:3001/v1"),
        "model": "auto",
        "key_env": "FREELLM_API_KEY",
    },
}

PROVIDER = os.getenv("LLM_PROVIDER", "groq")
_p = PROVIDERS[PROVIDER]
BASE_URL = _p["base_url"]
MODEL = os.getenv("LLM_MODEL") or _p["model"]
API_KEY = (os.getenv(_p["key_env"], "") if _p["key_env"] else "ollama") or "missing-key"

CHROMA_DIR = "./chroma_db"
DOCS_DIR = "./kb"
COLLECTION_NAME = "knowledge_base"
EMBED_MODEL = "all-MiniLM-L6-v2"
MAX_TOOL_ROUNDS = 6
MIN_RELEVANCE = 0.35  # below this similarity, treat retrieval as "not found"
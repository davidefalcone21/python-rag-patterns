import os

LLM_MODEL = os.getenv("LLM_MODEL", "llama3")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


SIMILARITY_TOP_K = int(os.getenv("SIMILARITY_TOP_K", "5"))

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CATALOG_PATH = os.path.join(DATA_DIR, "sample_catalog.csv")
ABOUT_PATH = os.path.join(DATA_DIR, "sample_about.md")

ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "ShopBot")
STORE_NAME = os.getenv("STORE_NAME", "Artisan Store")

import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:latest")

load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY', 'super-secret-key-12345')
ALGORITHM = "HS256"
ACCESS_TOKEN_LIB = 30
REFRESH_TOKEN_LIB = 7

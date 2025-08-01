import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables

class Config:
    # Directories
    PDF_DIRECTORY = os.getenv("PDF_DIRECTORY", "./docs") # Default to ../docs if not set in .env
    
    # Azure OpenAI Configuration
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
    
    # For backwards compatibility, also check regular OpenAI keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("AZURE_OPENAI_API_KEY")
    
    # Weaviate Configuration
    WEAVIATE_URL = os.getenv("WEAVIATE_URL")
    WEAVIATE_API_KEY = os.getenv("WEAVIATE_API_KEY")

    # Weaviate Specific
    WEAVIATE_CLASS_NAME = os.getenv("WEAVIATE_CLASS_NAME", "MyPDFKnowledge")

    # Chunking Parameters
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))

    # LLM Parameters (Azure deployment names)
    LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "gpt-4o-mini")  # This should be your Azure deployment name
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0"))

    # Embeddings Model (Azure deployment name)
    EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "text-embedding-ada-002")  # This should be your Azure deployment name

    # Retriever Parameters
    RETRIEVER_K = int(os.getenv("RETRIEVER_K", "3"))
    
    # Check if we're using Azure OpenAI
    @property
    def is_azure_openai(self):
        return bool(self.AZURE_OPENAI_API_KEY and self.AZURE_OPENAI_ENDPOINT)

    def validate_config(self):
        if self.is_azure_openai:
            if not self.AZURE_OPENAI_API_KEY:
                raise ValueError("AZURE_OPENAI_API_KEY not set in environment variables.")
            if not self.AZURE_OPENAI_ENDPOINT:
                raise ValueError("AZURE_OPENAI_ENDPOINT not set in environment variables.")
        else:
            if not self.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not set in environment variables.")
        
        if not self.WEAVIATE_URL:
            raise ValueError("WEAVIATE_URL not set in environment variables.")
        # Add more validations as needed

config = Config()
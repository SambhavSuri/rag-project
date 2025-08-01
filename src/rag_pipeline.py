import sys
import os
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from typing import List

# Add the parent directory of 'src' to the Python path
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.config import config
from src.utils import get_weaviate_client

class WeaviateRetriever:
    """Custom retriever for Weaviate v4 client."""
    
    def __init__(self, client, collection_name: str, k: int = 3):
        self.client = client
        self.collection_name = collection_name
        self.k = k
        self.collection = client.collections.get(collection_name)
    
    def get_relevant_documents(self, query: str) -> List[str]:
        """Retrieve relevant documents for a given query."""
        try:
            # Generate embedding for the query using our embeddings model
            if hasattr(self, '_embeddings'):
                query_embedding = self._embeddings.embed_query(query)
            else:
                # Fallback - we'll set this from the RAG pipeline
                query_embedding = None
            
            if query_embedding:
                # Perform vector search with the query embedding - optimized for speed
                response = self.collection.query.near_vector(
                    near_vector=query_embedding,
                    limit=self.k,  # Reduced from k*2 to k for faster retrieval
                    return_properties=["text_content", "source", "page"]
                )
            else:
                # Fallback to keyword search if no embedding available
                response = self.collection.query.bm25(
                    query=query,
                    limit=self.k,  # Reduced from k//2 to k for consistency
                    return_properties=["text_content", "source", "page"]
                )
            
            # Simplified deduplication for speed
            unique_docs = self._deduplicate_documents(response.objects)
            
            return self._format_documents(unique_docs)
            
        except Exception as e:
            print(f"Error retrieving documents: {e}")
            return []

    def _deduplicate_documents(self, documents):
        """Remove duplicate documents based on content."""
        seen = set()
        unique_docs = []
        for doc in documents:
            content_hash = hash(doc.properties.get("text_content", ""))
            if content_hash not in seen:
                seen.add(content_hash)
                unique_docs.append(doc)
        return unique_docs

    def _format_documents(self, documents):
        """Format documents for prompt - optimized for speed."""
        context_docs = []
        for doc in documents:
            content = doc.properties.get("text_content", "")
            source = doc.properties.get("source", "unknown")
            page = doc.properties.get("page", 0)
            
            # Simplified context formatting for speed
            context_entry = f"Document {source} (Page {page}): {content}"
            context_docs.append(context_entry)
        
        return context_docs

class RAGPipeline:
    def __init__(self):
        config.validate_config()
        print("--- Initializing RAG Pipeline ---")

        # --- Embedding (for query) ---
        if config.is_azure_openai:
            self.embeddings = AzureOpenAIEmbeddings(
                model=config.EMBEDDING_MODEL_NAME,
                azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
                api_key=config.AZURE_OPENAI_API_KEY,
                api_version=config.AZURE_OPENAI_API_VERSION,
                azure_deployment=config.EMBEDDING_MODEL_NAME
            )
        else:
            from langchain_openai import OpenAIEmbeddings
            self.embeddings = OpenAIEmbeddings(
                model=config.EMBEDDING_MODEL_NAME, 
                openai_api_key=config.OPENAI_API_KEY
            )

        # --- Vector Database (Retrieval) ---
        self.weaviate_client = get_weaviate_client()
        
        # Check if collection exists
        if not self.weaviate_client.collections.exists(config.WEAVIATE_CLASS_NAME):
            raise Exception(f"Weaviate collection '{config.WEAVIATE_CLASS_NAME}' does not exist. Please run data ingestion first.")
        
        self.retriever = WeaviateRetriever(
            client=self.weaviate_client,
            collection_name=config.WEAVIATE_CLASS_NAME,
            k=config.RETRIEVER_K
        )
        # Pass embeddings to retriever for query embedding
        self.retriever._embeddings = self.embeddings
        print("Retriever initialized.")

        # --- LLM for Generation ---
        if config.is_azure_openai:
            self.llm = AzureChatOpenAI(
                azure_deployment=config.LLM_MODEL_NAME,
                azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
                api_key=config.AZURE_OPENAI_API_KEY,
                api_version=config.AZURE_OPENAI_API_VERSION,
                temperature=config.LLM_TEMPERATURE
            )
        else:
            from langchain_openai import ChatOpenAI
            self.llm = ChatOpenAI(
                model_name=config.LLM_MODEL_NAME, 
                temperature=config.LLM_TEMPERATURE, 
                openai_api_key=config.OPENAI_API_KEY
            )

        # --- Augmentation (Prompt Template) ---
        self.prompt_template = ChatPromptTemplate.from_template(self._get_rag_prompt_template())

        print("RAG chain constructed.")
        print("--- RAG Pipeline Ready ---")

    def _get_rag_prompt_template(self):
        """Returns the RAG prompt template string."""
        return """You are a smart, concise AI assistant that provides brief, intelligent answers about the provided documents.

Your task is to answer questions based on the retrieved context. Please provide BRIEF, SMART responses that are:

1. **Concise**: Keep answers to 3-4 lines maximum
2. **Direct**: Get straight to the point
3. **Smart**: Use the most relevant information only
4. **Clear**: Make the answer easy to understand

Guidelines:
- Be BRIEF and CONCISE - aim for 3-4 lines only
- Focus on the most important information
- Avoid unnecessary details and explanations
- If the context doesn't contain enough information, say "Insufficient information available"
- For general questions without specific data, provide a general answer based on common knowledge
- Don't force precision if the data doesn't support it - general answers are acceptable
- Prioritize accuracy over length
- Use bullet points or short sentences for clarity

Context:
{context}

Question:
{question}

Provide a brief, smart answer (3-4 lines maximum):
"""

    def query(self, user_query: str, return_context: bool = False) -> str:
        """Executes the RAG pipeline for a given query."""
        try:
            # Retrieve relevant documents
            relevant_docs = self.retriever.get_relevant_documents(user_query)
            
            if not relevant_docs:
                return "I couldn't find any relevant information to answer your question."
            
            # Combine context
            context = "\n\n".join(relevant_docs)
            
            # Create prompt
            prompt_input = {
                "context": context,
                "question": user_query
            }
            
            # Generate response
            prompt = self.prompt_template.format(**prompt_input)
            response = self.llm.invoke(prompt)
            
            response_content = response.content if hasattr(response, 'content') else str(response)
            
            if return_context:
                return response_content, relevant_docs
            else:
                return response_content
            
        except Exception as e:
            print(f"Error during RAG query: {e}")
            return "An error occurred while processing your request. Please check logs for details."

    def close(self):
        """Close the Weaviate client connection."""
        if hasattr(self, 'weaviate_client') and self.weaviate_client:
            self.weaviate_client.close()

    def __del__(self):
        """Cleanup when the object is destroyed."""
        self.close()

if __name__ == "__main__":
    pipeline = RAGPipeline()
    try:
        while True:
            query_text = input("\nEnter your question (type 'exit' to quit): ")
            if query_text.lower() == 'exit':
                print("Exiting RAG pipeline.")
                break
            
            print("\nSearching and generating response...")
            response = pipeline.query(query_text)
            print("\n--- Answer ---")
            print(response)
            print("--------------")
    finally:
        pipeline.close()
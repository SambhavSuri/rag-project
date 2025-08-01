import sys
import os
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import AzureOpenAIEmbeddings
import weaviate.classes as wvc
import time

# Add the parent directory of 'src' and 'scripts' to the Python path
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.config import config
from src.utils import get_weaviate_client, delete_weaviate_class_if_exists

def ingest_data():
    """
    Loads PDF documents, chunks them, generates embeddings, and stores them in Weaviate.
    This script should be run only when the data changes or the vector DB needs to be re-indexed.
    """
    config.validate_config()
    print("--- Starting data ingestion process ---")

    # --- 1. Data Ingestion (Loading PDFs) ---
    print(f"Loading PDF documents from: {config.PDF_DIRECTORY}")
    loader = PyPDFDirectoryLoader(config.PDF_DIRECTORY)
    documents = loader.load()
    print(f"Loaded {len(documents)} raw documents.")

    if not documents:
        print(f"No documents found in {config.PDF_DIRECTORY}. Please add PDFs to this directory.")
        return

    # --- 2. Chunking ---
    print(f"Splitting documents into chunks (size: {config.CHUNK_SIZE}, overlap: {config.CHUNK_OVERLAP})")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        length_function=len,
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks.")

    # --- 3. Embedding and Vector Database Storage (Weaviate) ---
    print("Initializing Azure OpenAI Embeddings...")
    
    if config.is_azure_openai:
        embeddings = AzureOpenAIEmbeddings(
            model=config.EMBEDDING_MODEL_NAME,
            azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
            api_key=config.AZURE_OPENAI_API_KEY,
            api_version=config.AZURE_OPENAI_API_VERSION,
            azure_deployment=config.EMBEDDING_MODEL_NAME
        )
    else:
        from langchain_openai import OpenAIEmbeddings
        embeddings = OpenAIEmbeddings(
            model=config.EMBEDDING_MODEL_NAME, 
            openai_api_key=config.OPENAI_API_KEY
        )

    print("Connecting to Weaviate...")
    client = get_weaviate_client()

    try:
        # Clear previous data for the same class if desired (useful for development)
        delete_weaviate_class_if_exists(client, config.WEAVIATE_CLASS_NAME)

        # Create collection schema with simpler configuration
        print(f"Creating Weaviate collection: {config.WEAVIATE_CLASS_NAME}")
        
        # Use simpler collection creation that works with current API
        collection = client.collections.create(
            name=config.WEAVIATE_CLASS_NAME,
            properties=[
                wvc.config.Property(
                    name="text_content",
                    data_type=wvc.config.DataType.TEXT,
                    description="The text content of the document chunk"
                ),
                wvc.config.Property(
                    name="source",
                    data_type=wvc.config.DataType.TEXT,
                    description="The source file path"
                ),
                wvc.config.Property(
                    name="page",
                    data_type=wvc.config.DataType.INT,
                    description="The page number"
                )
            ]
            # Note: We'll handle embeddings through LangChain rather than Weaviate's built-in vectorizer
        )

        print(f"Adding {len(chunks)} documents to Weaviate. This may take a while...")
        
        # Prepare data for batch insertion with embeddings
        batch_data = []
        print("Generating embeddings...")
        
        for i, chunk in enumerate(chunks):
            # Extract metadata
            source = chunk.metadata.get('source', 'unknown')
            page = chunk.metadata.get('page', 0)
            
            # Generate embedding for this chunk
            embedding = embeddings.embed_query(chunk.page_content)
            
            batch_data.append({
                "properties": {
                    "text_content": chunk.page_content,
                    "source": source,
                    "page": page
                },
                "vector": embedding
            })
            
            # Progress indicator
            if (i + 1) % 10 == 0:
                print(f"Generated embeddings for {i + 1}/{len(chunks)} documents...")

        # Insert data in smaller batches for cloud reliability
        batch_size = 5  # Even smaller batches for cloud instances
        total_batches = (len(batch_data) + batch_size - 1) // batch_size
        
        print(f"Inserting documents in {total_batches} batches of {batch_size}...")
        successful_inserts = 0
        
        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = min((batch_num + 1) * batch_size, len(batch_data))
            current_batch = batch_data[start_idx:end_idx]
            
            # Try batch insert first
            batch_success = False
            try:
                collection.data.insert_many(current_batch)
                successful_inserts += len(current_batch)
                print(f"Batch {batch_num + 1}/{total_batches} completed ({successful_inserts}/{len(batch_data)} total)")
                batch_success = True
            except Exception as e:
                print(f"Batch {batch_num + 1} failed: {e}")
                print("Falling back to individual document insertion...")
            
            # If batch failed, try individual documents
            if not batch_success:
                for doc_idx, doc in enumerate(current_batch):
                    max_doc_retries = 3
                    for attempt in range(max_doc_retries):
                        try:
                            collection.data.insert(
                                properties=doc["properties"],
                                vector=doc["vector"]
                            )
                            successful_inserts += 1
                            break
                        except Exception as doc_e:
                            if attempt < max_doc_retries - 1:
                                print(f"Document insert attempt {attempt + 1} failed, retrying...")
                                time.sleep(1)
                            else:
                                print(f"Failed to insert document after {max_doc_retries} attempts: {doc_e}")
                
                print(f"Individual inserts for batch {batch_num + 1} completed ({successful_inserts}/{len(batch_data)} total)")
            
            # Delay between batches for cloud instances
            if batch_num < total_batches - 1:
                time.sleep(2)  # Longer delay for stability
        
        print(f"Successfully inserted {successful_inserts}/{len(chunks)} documents into Weaviate collection '{config.WEAVIATE_CLASS_NAME}'")
        
        if successful_inserts == len(chunks):
            print("--- Data ingestion complete ---")
        else:
            print(f"--- Data ingestion completed with {len(chunks) - successful_inserts} failed inserts ---")
        
    except Exception as e:
        print(f"Error during ingestion: {e}")
        raise e
    finally:
        # Close the client connection
        client.close()

if __name__ == "__main__":
    ingest_data()
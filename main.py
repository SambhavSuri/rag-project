import argparse
import sys
import os

# Add necessary paths for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'scripts')))

from scripts.ingest_data import ingest_data
from src.rag_pipeline import RAGPipeline

def run_ingestion():
    """Runs the data ingestion script."""
    ingest_data()

def run_rag_app():
    """Runs the interactive RAG application."""
    pipeline = RAGPipeline()
    try:
        print("\n--- RAG Application Started ---")
        while True:
            query_text = input("\nEnter your question (type 'exit' to quit): ")
            if query_text.lower() == 'exit':
                print("Exiting RAG application.")
                break
            
            print("\nSearching and generating response...")
            response = pipeline.query(query_text)
            print("\n--- Answer ---")
            print(response)
            print("--------------")
    finally:
        pipeline.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run RAG pipeline components.")
    parser.add_argument(
        "action",
        choices=["ingest", "serve"],
        help="Specify the action: 'ingest' to run data ingestion, 'serve' to run the RAG application."
    )
    
    args = parser.parse_args()

    if args.action == "ingest":
        run_ingestion()
    elif args.action == "serve":
        run_rag_app()
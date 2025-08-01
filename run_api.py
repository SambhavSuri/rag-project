#!/usr/bin/env python3
"""
FastAPI RAG Service Launcher
Starts the FastAPI server for the RAG system.
"""

import subprocess
import sys
import os
import signal
import time

def main():
    print("🚀 Starting RAG Document Assistant API...")
    print("📖 API Documentation will be available at: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("⚙️  Configuration: http://localhost:8000/config")
    print("📊 Statistics: http://localhost:8000/stats")
    print("\n💡 To test the API:")
    print("   curl -X POST 'http://localhost:8000/query' \\")
    print("        -H 'Content-Type: application/json' \\")
    print("        -d '{\"query\": \"What is this document about?\"}'")
    print("\n⏹️  Press Ctrl+C to stop the server\n")
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    try:
        # Start the FastAPI server
        subprocess.run([
            sys.executable, "-m", "uvicorn", "api_app:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload",
            "--log-level", "info"
        ], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 
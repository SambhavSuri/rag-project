#!/usr/bin/env python3
"""
Launcher script for the RAG Streamlit application.
This script sets up the environment and runs the Streamlit app.
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit application."""
    print("🚀 Starting RAG Document Assistant...")
    print("📚 Streamlit web interface will open in your browser")
    print("🌐 If it doesn't open automatically, go to: http://localhost:8501")
    print("=" * 50)
    
    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Change to the script directory
    os.chdir(script_dir)
    
    # Run streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ], check=True)
    except KeyboardInterrupt:
        print("\n👋 Streamlit app stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running Streamlit: {e}")
        print("💡 Make sure you have installed the requirements: pip install -r requirements.txt")
    except FileNotFoundError:
        print("❌ Streamlit not found. Please install it: pip install streamlit")

if __name__ == "__main__":
    main() 
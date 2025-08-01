#!/usr/bin/env python3
"""
Test script for the RAG FastAPI service
Demonstrates how to integrate with other projects.
"""

import requests
import json
import time
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health endpoint."""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['status']}")
            print(f"   RAG Pipeline loaded: {data['rag_pipeline_loaded']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server. Make sure it's running on port 8000.")
        return False

def test_config():
    """Test the config endpoint."""
    print("\n⚙️  Testing config endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/config")
        if response.status_code == 200:
            data = response.json()
            print("✅ Configuration retrieved:")
            print(f"   Weaviate URL: {data['weaviate_url']}")
            print(f"   Collection: {data['weaviate_collection']}")
            print(f"   LLM Model: {data['llm_model']}")
            print(f"   Embedding Model: {data['embedding_model']}")
            return True
        else:
            print(f"❌ Config check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error getting config: {e}")
        return False

def test_simple_query(query: str):
    """Test the simple query endpoint."""
    print(f"\n🔍 Testing simple query: '{query}'")
    try:
        response = requests.post(f"{BASE_URL}/query/simple", data=query)
        if response.status_code == 200:
            data = response.json()
            print("✅ Simple query successful:")
            print(f"   Query: {data['query']}")
            print(f"   Response: {data['response'][:200]}...")
            return True
        else:
            print(f"❌ Simple query failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error in simple query: {e}")
        return False

def test_advanced_query(query: str, temperature: float = 0.0, k_documents: int = 3, return_context: bool = False):
    """Test the advanced query endpoint."""
    print(f"\n🔍 Testing advanced query: '{query}'")
    print(f"   Temperature: {temperature}, K: {k_documents}, Context: {return_context}")
    
    payload = {
        "query": query,
        "temperature": temperature,
        "k_documents": k_documents,
        "return_context": return_context,
        "response_detail": "detailed"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/query",
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload)
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Advanced query successful:")
            print(f"   Query: {data['query']}")
            print(f"   Response: {data['response'][:200]}...")
            print(f"   Query Time: {data['metadata']['query_time_seconds']}s")
            print(f"   Response Length: {data['metadata']['response_length']} chars")
            
            if return_context and data.get('context_documents'):
                print(f"   Context Documents: {len(data['context_documents'])} retrieved")
            
            return True
        else:
            print(f"❌ Advanced query failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error in advanced query: {e}")
        return False

def demonstrate_integration():
    """Demonstrate how to integrate with other projects."""
    print("\n" + "="*60)
    print("🔗 INTEGRATION EXAMPLES FOR OTHER PROJECTS")
    print("="*60)
    
    # Example 1: Simple integration
    print("\n📝 Example 1: Simple Integration")
    print("```python")
    print("import requests")
    print("")
    print("def ask_rag_question(question: str) -> str:")
    print("    response = requests.post(")
    print("        'http://localhost:8000/query/simple',")
    print("        data=question")
    print("    )")
    print("    return response.json()['response']")
    print("")
    print("# Usage:")
    print("answer = ask_rag_question('What is this document about?')")
    print("print(answer)")
    print("```")
    
    # Example 2: Advanced integration
    print("\n📝 Example 2: Advanced Integration")
    print("```python")
    print("import requests")
    print("import json")
    print("")
    print("def ask_rag_advanced(question: str, temperature: float = 0.0, k: int = 3):")
    print("    payload = {")
    print("        'query': question,")
    print("        'temperature': temperature,")
    print("        'k_documents': k,")
    print("        'return_context': True")
    print("    }")
    print("    response = requests.post(")
    print("        'http://localhost:8000/query',")
    print("        headers={'Content-Type': 'application/json'},")
    print("        data=json.dumps(payload)")
    print("    )")
    print("    return response.json()")
    print("")
    print("# Usage:")
    print("result = ask_rag_advanced('Explain the main concepts', temperature=0.7, k=5)")
    print("print(f'Answer: {result[\"response\"]}')")
    print("print(f'Context: {result[\"context_documents\"]}')")
    print("```")
    
    # Example 3: Health check
    print("\n📝 Example 3: Health Check")
    print("```python")
    print("import requests")
    print("")
    print("def check_rag_health():")
    print("    try:")
    print("        response = requests.get('http://localhost:8000/health')")
    print("        return response.json()['status'] == 'healthy'")
    print("    except:")
    print("        return False")
    print("")
    print("# Usage:")
    print("if check_rag_health():")
    print("    print('RAG service is ready')")
    print("else:")
    print("    print('RAG service is not available')")
    print("```")

def main():
    """Main test function."""
    print("🧪 RAG FastAPI Service Test")
    print("="*40)
    
    # Test basic endpoints
    if not test_health():
        print("\n❌ API server is not running. Please start it first:")
        print("   python3 run_api.py")
        return
    
    test_config()
    
    # Test queries
    test_queries = [
        "What is this document about?",
        "Can you summarize the main points?",
        "What are the key concepts discussed?"
    ]
    
    for query in test_queries:
        test_simple_query(query)
        time.sleep(1)  # Small delay between requests
    
    # Test advanced query
    test_advanced_query(
        "Explain the main concepts in detail",
        temperature=0.3,
        k_documents=5,
        return_context=True
    )
    
    # Show integration examples
    demonstrate_integration()
    
    print("\n✅ All tests completed!")
    print("\n💡 To use this API in your other projects:")
    print("   1. Start the API: python3 run_api.py")
    print("   2. Use the integration examples above")
    print("   3. Access docs at: http://localhost:8000/docs")

if __name__ == "__main__":
    main() 
# RAG Document Assistant API

A FastAPI-based REST API for the RAG (Retrieval-Augmented Generation) document assistant system. This API allows you to integrate the RAG system with other projects and applications.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Environment
Create a `.env` file with your credentials:
```bash
cp .env.example .env
# Edit .env with your actual API keys
```

### 3. Start the API Server
```bash
python3 run_api.py
```

The API will be available at `http://localhost:8000`

## 📖 API Documentation

Once the server is running, you can access:
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🔗 API Endpoints

### 1. Health Check
```http
GET /health
```
Returns the health status of the RAG pipeline.

### 2. Configuration
```http
GET /config
```
Returns current configuration settings.

### 3. Simple Query
```http
POST /query/simple
Content-Type: text/plain

What is this document about?
```

### 4. Advanced Query
```http
POST /query
Content-Type: application/json

{
  "query": "What is this document about?",
  "temperature": 0.0,
  "k_documents": 3,
  "return_context": false,
  "response_detail": "detailed"
}
```

### 5. Statistics
```http
GET /stats
```
Returns API usage statistics and available endpoints.

## 🔧 Integration Examples

### Python Integration

#### Simple Integration
```python
import requests

def ask_rag_question(question: str) -> str:
    """Simple function to ask questions to the RAG system."""
    try:
        response = requests.post(
            'http://localhost:8000/query/simple',
            data=question
        )
        return response.json()['response']
    except Exception as e:
        return f"Error: {str(e)}"

# Usage
answer = ask_rag_question("What is this document about?")
print(answer)
```

#### Advanced Integration
```python
import requests
import json

def ask_rag_advanced(question: str, temperature: float = 0.0, k: int = 3):
    """Advanced function with configurable parameters."""
    payload = {
        "query": question,
        "temperature": temperature,
        "k_documents": k,
        "return_context": True,
        "response_detail": "detailed"
    }
    
    try:
        response = requests.post(
            'http://localhost:8000/query',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload)
        )
        return response.json()
    except Exception as e:
        return {"error": str(e)}

# Usage
result = ask_rag_advanced("Explain the main concepts", temperature=0.7, k=5)
print(f"Answer: {result['response']}")
print(f"Context: {result['context_documents']}")
```

#### Health Check Integration
```python
import requests

def check_rag_health():
    """Check if the RAG service is healthy."""
    try:
        response = requests.get('http://localhost:8000/health')
        return response.json()['status'] == 'healthy'
    except:
        return False

# Usage
if check_rag_health():
    print("RAG service is ready")
else:
    print("RAG service is not available")
```

### JavaScript/Node.js Integration

```javascript
const axios = require('axios');

async function askRAGQuestion(question) {
    try {
        const response = await axios.post('http://localhost:8000/query/simple', question);
        return response.data.response;
    } catch (error) {
        console.error('Error:', error.message);
        return null;
    }
}

async function askRAGAdvanced(question, temperature = 0.0, k = 3) {
    try {
        const payload = {
            query: question,
            temperature: temperature,
            k_documents: k,
            return_context: true
        };
        
        const response = await axios.post('http://localhost:8000/query', payload);
        return response.data;
    } catch (error) {
        console.error('Error:', error.message);
        return null;
    }
}

// Usage
askRAGQuestion("What is this document about?").then(answer => {
    console.log(answer);
});
```

### cURL Examples

#### Simple Query
```bash
curl -X POST 'http://localhost:8000/query/simple' \
     -H 'Content-Type: text/plain' \
     -d 'What is this document about?'
```

#### Advanced Query
```bash
curl -X POST 'http://localhost:8000/query' \
     -H 'Content-Type: application/json' \
     -d '{
       "query": "Explain the main concepts",
       "temperature": 0.3,
       "k_documents": 5,
       "return_context": true
     }'
```

#### Health Check
```bash
curl http://localhost:8000/health
```

## 🧪 Testing

Run the test script to verify the API is working:

```bash
python3 test_api.py
```

This will:
- Test all endpoints
- Show integration examples
- Verify the API is functioning correctly

## ⚙️ Configuration

The API uses the same configuration as the main RAG system. Key parameters:

- `LLM_TEMPERATURE`: Controls response creativity (0.0-2.0)
- `RETRIEVER_K`: Number of documents to retrieve (1-20)
- `WEAVIATE_URL`: Vector database URL
- `WEAVIATE_COLLECTION`: Collection name

## 🔒 Security Considerations

1. **CORS**: Currently allows all origins. Configure properly for production
2. **Authentication**: Add authentication middleware for production use
3. **Rate Limiting**: Consider adding rate limiting for production
4. **Environment Variables**: Never commit `.env` files

## 🚀 Production Deployment

### Using Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "api_app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Using Gunicorn
```bash
pip install gunicorn
gunicorn api_app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📊 Response Format

### Successful Response
```json
{
  "query": "What is this document about?",
  "response": "This document discusses...",
  "context_documents": ["doc1", "doc2"],
  "metadata": {
    "query_time_seconds": 1.234,
    "response_length": 500,
    "temperature": 0.0,
    "k_documents": 3,
    "response_detail": "detailed"
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

### Error Response
```json
{
  "detail": "Error message here"
}
```

## 🔧 Troubleshooting

### Common Issues

1. **Connection Refused**: Make sure the API server is running
2. **RAG Pipeline Not Initialized**: Check your environment variables
3. **Weaviate Connection Error**: Verify your Weaviate credentials
4. **OpenAI API Error**: Check your OpenAI API key

### Debug Mode
Start the server with debug logging:
```bash
uvicorn api_app:app --reload --log-level debug
```

## 📝 License

This API is part of the RAG Document Assistant project.

---

For more information, see the main project documentation or visit the API docs at `http://localhost:8000/docs` when the server is running. 
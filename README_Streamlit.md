# 📚 RAG Document Assistant - Streamlit Interface

A beautiful web interface for your RAG (Retrieval-Augmented Generation) system built with Streamlit.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Your Environment
Make sure you have your `.env` file configured with:
- Azure OpenAI API credentials
- Weaviate connection details
- Model configurations

### 3. Run Data Ingestion (First Time Only)
```bash
python main.py ingest
```

### 4. Launch the Streamlit App
```bash
# Option 1: Using the launcher script
python run_streamlit.py

# Option 2: Direct streamlit command
streamlit run streamlit_app.py
```

The app will open automatically in your browser at `http://localhost:8501`

## 🎯 Features

### ✨ Interactive Web Interface
- **Beautiful UI**: Clean, modern interface with custom styling
- **Real-time Responses**: Instant answers to your questions
- **Performance Metrics**: Track query times and response quality
- **Query History**: View your recent questions and answers

### ⚙️ Configurable Settings
- **Temperature Control**: Adjust response creativity (0.0 - 1.0)
- **Retrieval Count**: Control how many documents to retrieve (1-10)
- **Detail Level**: Choose response detail (Brief/Detailed/Comprehensive)
- **Context Display**: Toggle to see retrieved document chunks

### 📊 Analytics Dashboard
- **Query Statistics**: Track total queries and average response time
- **Performance Metrics**: Monitor system performance
- **Recent Queries**: View your query history with timestamps

## 🎨 Interface Overview

### Main Features:
1. **Query Input**: Large text area for entering questions
2. **Configuration Sidebar**: Adjust model settings and view system info
3. **Response Display**: Beautifully formatted answers with metrics
4. **Context Viewer**: Optional display of retrieved document chunks
5. **Statistics Panel**: Real-time performance metrics

### Sidebar Configuration:
- **Model Settings**: Temperature and retrieval count sliders
- **Current Settings**: Display of active configuration
- **System Info**: Technical details about your setup

## 🔧 Customization

### Styling
The app uses custom CSS for a professional look. You can modify the styling in the `streamlit_app.py` file:

```python
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    /* Add your custom styles here */
</style>
""", unsafe_allow_html=True)
```

### Adding New Features
You can easily extend the app by:
1. Adding new sidebar controls
2. Creating additional visualization components
3. Implementing new query options
4. Adding export functionality

## 🐛 Troubleshooting

### Common Issues:

1. **"RAG Pipeline not available"**
   - Ensure you've run data ingestion: `python main.py ingest`
   - Check your `.env` file configuration
   - Verify Weaviate connection

2. **"Streamlit not found"**
   - Install Streamlit: `pip install streamlit`
   - Or install all requirements: `pip install -r requirements.txt`

3. **Slow responses**
   - Check your internet connection
   - Verify Azure OpenAI API status
   - Consider reducing retrieval count

4. **Empty responses**
   - Check if documents were properly ingested
   - Verify your question is relevant to the documents
   - Try adjusting the temperature setting

## 📈 Performance Tips

1. **Optimal Settings**:
   - Temperature: 0.3 for balanced responses
   - Retrieval Count: 5-7 for comprehensive answers
   - Enable context display for debugging

2. **Query Optimization**:
   - Be specific in your questions
   - Use relevant keywords from your documents
   - Try different phrasings if you don't get good results

3. **System Monitoring**:
   - Watch the performance metrics
   - Monitor query response times
   - Check the retrieved context quality

## 🔄 Workflow

### Typical Usage:
1. **Start the app**: `python run_streamlit.py`
2. **Enter your question** in the text area
3. **Adjust settings** in the sidebar if needed
4. **Click "Search & Generate Response"**
5. **Review the response** and context
6. **Check metrics** to understand performance
7. **Repeat** with follow-up questions

### Best Practices:
- Start with broad questions, then get more specific
- Use the context display to understand what documents were retrieved
- Monitor the performance metrics to optimize your queries
- Save important responses by copying them

## 🎯 Example Queries

Try these types of questions:
- "What are the main features of the system?"
- "How does the authentication process work?"
- "What are the system requirements?"
- "Explain the data processing workflow"
- "What are the security considerations?"

## 🚀 Deployment

### Local Development:
```bash
streamlit run streamlit_app.py --server.port 8501
```

### Production Deployment:
For production deployment, consider:
- Using Streamlit Cloud
- Setting up proper authentication
- Implementing rate limiting
- Adding monitoring and logging
- Using environment-specific configurations

## 📝 File Structure

```
Rag_Project/
├── streamlit_app.py          # Main Streamlit application
├── run_streamlit.py          # Launcher script
├── README_Streamlit.md       # This file
├── main.py                   # CLI interface
├── requirements.txt          # Dependencies
├── src/                      # RAG pipeline code
├── scripts/                  # Data ingestion
└── docs/                     # Your PDF documents
```

## 🤝 Contributing

To enhance the Streamlit interface:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Verify your environment configuration
3. Review the error messages in the Streamlit interface
4. Check the console output for detailed error information

---

**Happy Querying! 🎉** 
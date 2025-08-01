import streamlit as st
import sys
import os
from datetime import datetime
import time

# Add the src directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from src.rag_pipeline import RAGPipeline
from src.config import config

# Page configuration
st.set_page_config(
    page_title="RAG Document Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .response-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .context-box {
        background-color: #fff3cd;
        padding: 0.5rem;
        border-radius: 0.3rem;
        border-left: 3px solid #ffc107;
        margin: 0.5rem 0;
        font-size: 0.9rem;
    }
    .metric-card {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin: 0.5rem;
    }
    .stButton > button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 0.3rem;
    }
    .stButton > button:hover {
        background-color: #0d5aa7;
    }
</style>
""", unsafe_allow_html=True)

def initialize_rag_pipeline():
    """Initialize the RAG pipeline with error handling."""
    try:
        with st.spinner("Initializing RAG Pipeline..."):
            pipeline = RAGPipeline()
            st.success("✅ RAG Pipeline initialized successfully!")
            return pipeline
    except Exception as e:
        st.error(f"❌ Failed to initialize RAG Pipeline: {str(e)}")
        st.info("Please ensure you have run data ingestion first using: `python main.py ingest`")
        return None

def display_metrics(pipeline, query_time, response_length):
    """Display performance metrics."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Query Time", f"{query_time:.2f}s")
    
    with col2:
        st.metric("Response Length", f"{response_length} chars")
    
    with col3:
        st.metric("Documents Retrieved", "3-5")
    
    with col4:
        st.metric("Model Used", config.LLM_MODEL_NAME)

def display_context_info(context_docs):
    """Display information about retrieved context."""
    if context_docs:
        st.subheader("📄 Retrieved Context")
        
        # Show context summary
        context_summary = f"Retrieved {len(context_docs)} document chunks"
        st.info(context_summary)
        
        # Show detailed context in expandable sections
        with st.expander("View Retrieved Context Details"):
            for i, doc in enumerate(context_docs, 1):
                st.markdown(f"**Document {i}:**")
                st.markdown(f"```\n{doc}\n```")
                st.divider()

def main():
    # Header
    st.markdown('<h1 class="main-header">📚 RAG Document Assistant</h1>', unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Model settings
        st.subheader("Model Settings")
        temperature = st.slider("Temperature", 0.0, 1.0, config.LLM_TEMPERATURE, 0.1, 
                              help="Higher values make responses more creative")
        
        retriever_k = st.slider("Documents to Retrieve", 1, 10, config.RETRIEVER_K, 1,
                               help="Number of document chunks to retrieve")
        
        # Display current configuration
        st.subheader("Current Settings")
        st.info(f"""
        - **LLM Model**: {config.LLM_MODEL_NAME}
        - **Embedding Model**: {config.EMBEDDING_MODEL_NAME}
        - **Vector DB**: Weaviate
        - **Temperature**: {temperature}
        - **Retrieval Count**: {retriever_k}
        """)
        
        # System info
        st.subheader("ℹ️ System Info")
        st.info(f"""
        - **Collection**: {config.WEAVIATE_CLASS_NAME}
        - **Chunk Size**: {config.CHUNK_SIZE}
        - **Chunk Overlap**: {config.CHUNK_OVERLAP}
        """)

    # Initialize RAG pipeline
    if 'pipeline' not in st.session_state:
        st.session_state.pipeline = initialize_rag_pipeline()
    
    if st.session_state.pipeline is None:
        st.error("❌ RAG Pipeline not available. Please check your configuration and try again.")
        return

    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("💬 Ask Questions About Your Documents")
        
        # Query input
        user_query = st.text_area(
            "Enter your question:",
            placeholder="e.g., What are the main features of the system?",
            height=100,
            key="user_query"
        )
        
        # Query options
        col_a, col_b = st.columns(2)
        with col_a:
            detail_level = st.selectbox(
                "Response Detail Level:",
                ["Detailed", "Comprehensive", "Brief"],
                help="Choose how detailed you want the response to be"
            )
        
        with col_b:
            show_context = st.checkbox(
                "Show Retrieved Context",
                value=False,
                help="Display the document chunks used to generate the response"
            )
        
        # Submit button
        if st.button("🔍 Search & Generate Response", type="primary"):
            if user_query.strip():
                # Process the query
                with st.spinner("Searching documents and generating response..."):
                    start_time = time.time()
                    
                    try:
                        # Get response from RAG pipeline
                        if show_context:
                            response, context_docs = st.session_state.pipeline.query(user_query, return_context=True)
                        else:
                            response = st.session_state.pipeline.query(user_query)
                            context_docs = []
                        
                        query_time = time.time() - start_time
                        
                        # Display response
                        st.subheader("📝 Response")
                        st.markdown('<div class="response-box">', unsafe_allow_html=True)
                        st.markdown(response)
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Display metrics
                        display_metrics(st.session_state.pipeline, query_time, len(response))
                        
                        # Show context if requested
                        if show_context and context_docs:
                            display_context_info(context_docs)
                        
                        # Store in session state for history
                        if 'query_history' not in st.session_state:
                            st.session_state.query_history = []
                        
                        st.session_state.query_history.append({
                            'timestamp': datetime.now(),
                            'query': user_query,
                            'response': response,
                            'detail_level': detail_level,
                            'query_time': query_time
                        })
                        
                    except Exception as e:
                        st.error(f"❌ Error processing query: {str(e)}")
                        st.info("Please try again or check your configuration.")
            else:
                st.warning("⚠️ Please enter a question.")

    with col2:
        st.header("📊 Quick Stats")
        
        # Display some statistics
        if 'query_history' in st.session_state and st.session_state.query_history:
            total_queries = len(st.session_state.query_history)
            avg_time = sum(q['query_time'] for q in st.session_state.query_history) / total_queries
            
            st.metric("Total Queries", total_queries)
            st.metric("Avg Response Time", f"{avg_time:.2f}s")
            
            # Recent queries
            st.subheader("🕒 Recent Queries")
            for i, hist in enumerate(st.session_state.query_history[-3:], 1):
                with st.expander(f"Query {i}: {hist['query'][:50]}..."):
                    st.write(f"**Time:** {hist['timestamp'].strftime('%H:%M:%S')}")
                    st.write(f"**Detail Level:** {hist['detail_level']}")
                    st.write(f"**Response Time:** {hist['query_time']:.2f}s")
                    st.write("**Response:**")
                    st.markdown(hist['response'][:200] + "..." if len(hist['response']) > 200 else hist['response'])
        else:
            st.info("No queries yet. Start asking questions to see statistics!")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Built with Streamlit • Powered by OpenAI & Weaviate</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main() 
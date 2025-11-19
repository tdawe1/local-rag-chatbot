import streamlit as st
import os
import tempfile
from pathlib import Path

import config
from src.rag_pipeline import RAGPipeline
from src.vectorstore import VectorStore
from src.document_loader import DocumentLoader, TextSplitter
from src.ui_components import (
    render_sidebar,
    render_sources,
    render_welcome_message,
    render_error_message,
    render_info_message,
    render_success_message
)
from src.index_manager import IndexManager
from src.personas import list_personas

st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'rag_pipeline' not in st.session_state:
    st.session_state.rag_pipeline = None

if 'vectorstore' not in st.session_state:
    st.session_state.vectorstore = None

if 'index_manager' not in st.session_state:
    st.session_state.index_manager = IndexManager()

if 'available_indexes' not in st.session_state:
    st.session_state.available_indexes = st.session_state.index_manager.list_indexes()

if 'current_settings' not in st.session_state:
    st.session_state.current_settings = {
        'model': config.DEFAULT_MODEL,
        'persona': 'assistant'
    }

settings = render_sidebar()

if (st.session_state.rag_pipeline is None or 
    settings['model'] != st.session_state.current_settings['model'] or
    settings['persona'] != st.session_state.current_settings['persona']):
    
    st.session_state.rag_pipeline = RAGPipeline(
        model=settings['model'],
        vectorstore=st.session_state.vectorstore,
        persona=settings['persona']
    )
    st.session_state.current_settings['model'] = settings['model']
    st.session_state.current_settings['persona'] = settings['persona']

if settings['uploaded_files']:
    if st.sidebar.button("📥 Process Uploaded Files"):
        with st.spinner("Processing documents..."):
            try:
                temp_dir = tempfile.mkdtemp()
                all_documents = []
                
                for uploaded_file in settings['uploaded_files']:
                    temp_path = os.path.join(temp_dir, uploaded_file.name)
                    
                    with open(temp_path, 'wb') as f:
                        f.write(uploaded_file.getbuffer())
                    
                    loader = DocumentLoader()
                    docs = loader.load_document(temp_path)
                    all_documents.extend(docs)
                
                if all_documents:
                    splitter = TextSplitter(
                        chunk_size=config.CHUNK_SIZE,
                        chunk_overlap=config.CHUNK_OVERLAP
                    )
                    split_docs = splitter.split_documents(all_documents)
                    
                    if st.session_state.vectorstore is None:
                        st.session_state.vectorstore = VectorStore()
                    
                    st.session_state.vectorstore.add_documents(split_docs)
                    
                    st.session_state.rag_pipeline.vectorstore = st.session_state.vectorstore
                    
                    render_success_message(
                        f"Processed {len(all_documents)} documents ({len(split_docs)} chunks)"
                    )
                else:
                    render_error_message("No documents could be processed")
            
            except Exception as e:
                render_error_message(f"Error processing documents: {str(e)}")

with st.sidebar:
    st.divider()
    st.subheader("📊 Status")
    
    doc_count = st.session_state.vectorstore.get_document_count() if st.session_state.vectorstore else 0
    st.metric("Indexed Documents", doc_count)
    
    is_connected = st.session_state.rag_pipeline and st.session_state.rag_pipeline._check_ollama_connection()
    connection_status = "🟢 Connected" if is_connected else "🔴 Not Connected"
    st.metric("Ollama Status", connection_status)
    
    if not is_connected:
        st.warning("⚠️ Ollama not detected. Install Ollama locally and run 'ollama serve' to use this chatbot. Visit https://ollama.com for setup instructions.")

st.title("🤖 Local RAG Assistant")

if not st.session_state.messages:
    render_welcome_message()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        if message.get("sources"):
            render_sources(message["sources"])

if prompt := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        sources_placeholder = st.empty()
        
        full_response = ""
        sources = []
        
        try:
            for chunk in st.session_state.rag_pipeline.stream_query(
                prompt,
                use_rag=settings['use_rag'],
                k=settings['k_results']
            ):
                if chunk.get('error'):
                    message_placeholder.error(chunk.get('token', 'Unknown error'))
                    break
                
                if 'sources' in chunk:
                    sources = chunk['sources']
                
                if 'token' in chunk:
                    full_response += chunk['token']
                    message_placeholder.markdown(full_response + "▌")
                
                if chunk.get('done') and not chunk.get('error'):
                    message_placeholder.markdown(full_response)
                    
                    if sources:
                        with sources_placeholder.container():
                            render_sources(sources)
                    break
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": full_response,
                "sources": sources
            })
        
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            message_placeholder.error(error_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg,
                "sources": []
            })

with st.sidebar:
    with st.expander("ℹ️ About"):
        st.markdown("""
        **Local RAG Assistant**
        
        A privacy-first chatbot powered by:
        - 🦙 Ollama (local LLM)
        - 🔍 FAISS (vector search)
        - 🎭 LangChain (orchestration)
        - 📚 RAG (document retrieval)
        
        All processing happens locally on your machine.
        """)

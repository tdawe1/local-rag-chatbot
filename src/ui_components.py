import streamlit as st
from typing import List, Dict

def render_sidebar():
    with st.sidebar:
        st.title("⚙️ Settings")
        
        model = st.selectbox(
            "Model",
            ["llama3:8b", "mistral:7b", "llama3:70b"],
            help="Select the LLM model to use"
        )
        
        persona = st.selectbox(
            "Persona",
            ["assistant", "coder", "researcher", "teacher", "creative"],
            help="Select the assistant's personality"
        )
        
        use_rag = st.checkbox("Use RAG", value=True, help="Enable document retrieval")
        
        k_results = st.slider(
            "Top K Results",
            min_value=1,
            max_value=10,
            value=4,
            help="Number of document chunks to retrieve"
        )
        
        st.divider()
        
        st.subheader("📚 Document Upload")
        uploaded_files = st.file_uploader(
            "Upload documents",
            type=['pdf', 'txt', 'md', 'html'],
            accept_multiple_files=True,
            help="Upload PDF, TXT, MD, or HTML files"
        )
        
        st.divider()
        
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        return {
            'model': model,
            'persona': persona,
            'use_rag': use_rag,
            'k_results': k_results,
            'uploaded_files': uploaded_files
        }

def render_sources(sources: List[Dict]):
    if not sources:
        return
    
    st.markdown("---")
    st.markdown("### 📄 Sources")
    
    for i, source in enumerate(sources, 1):
        with st.expander(f"Source {i}: {source['source']}", expanded=False):
            if source.get('page'):
                st.markdown(f"**Page:** {source['page']}")
            st.markdown(f"**Relevance Score:** {source['score']:.4f}")
            st.markdown("**Content:**")
            st.text(source['content'])

def render_welcome_message():
    st.markdown("""
    # 🤖 Local RAG Assistant
    
    Welcome! This is a privacy-first RAG chatbot running on Ollama.
    
    ### Getting Started
    
    1. **Ensure Ollama is running** on your machine
    2. **Upload documents** using the sidebar
    3. **Ask questions** about your documents
    4. **Customize settings** like model and persona
    
    ### Features
    
    - 📚 Document chat with citations
    - 🧠 Multiple AI personas
    - 🔧 Tool usage capabilities
    - 🔒 Fully private and local
    - 💬 Conversation memory
    
    Start by asking a question below!
    """)

def render_error_message(error: str):
    st.error(f"❌ {error}")

def render_info_message(message: str):
    st.info(f"ℹ️ {message}")

def render_success_message(message: str):
    st.success(f"✅ {message}")

def render_index_manager():
    st.subheader("📑 Index Management")
    
    tab1, tab2, tab3 = st.tabs(["Create Index", "Load Index", "Manage Indexes"])
    
    with tab1:
        st.markdown("Create a new document index")
        index_name = st.text_input("Index Name", key="new_index_name")
        index_desc = st.text_area("Description", key="new_index_desc")
        
        if st.button("Create from Uploaded Documents"):
            if not index_name:
                st.error("Please provide an index name")
            else:
                st.info(f"Creating index '{index_name}'...")
    
    with tab2:
        st.markdown("Load an existing index")
        available_indexes = st.session_state.get('available_indexes', [])
        
        if available_indexes:
            selected_index = st.selectbox(
                "Select Index",
                [idx['name'] for idx in available_indexes]
            )
            if st.button("Load Index"):
                st.success(f"Loaded index: {selected_index}")
        else:
            st.info("No indexes available. Create one first.")
    
    with tab3:
        st.markdown("View and delete indexes")
        available_indexes = st.session_state.get('available_indexes', [])
        
        if available_indexes:
            for idx in available_indexes:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{idx['name']}**")
                    st.caption(f"{idx.get('description', 'No description')}")
                with col2:
                    if st.button("Delete", key=f"del_{idx['name']}"):
                        st.warning(f"Delete {idx['name']}?")
        else:
            st.info("No indexes found.")

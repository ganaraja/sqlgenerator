#!/usr/bin/env python3
"""
Streamlit Web Interface for Sql Generator Bot
"""

import streamlit as st
import requests
from sql_generator_bot import SqlGeneratorBot

# Page configuration
st.set_page_config(
    page_title="Sql Generator Bot",
    page_icon="🤵",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
    }
    .header-icon {
        font-size: 3rem;
        filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.1));
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .response-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin-top: 1rem;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'bot' not in st.session_state:
    st.session_state.bot = None
if 'response_text' not in st.session_state:
    st.session_state.response_text = ""
if 'input_text' not in st.session_state:
    st.session_state.input_text = ""
if 'schema_content' not in st.session_state:
    st.session_state.schema_content = ""

def initialize_bot():
    """Initialize the bot with settings from sidebar."""
    if st.session_state.bot is None or st.session_state.ollama_url != st.session_state.get('ollama_url_prev', '') or st.session_state.model != st.session_state.get('model_prev', '') or st.session_state.schema_content != st.session_state.get('schema_prev', ''):
        st.session_state.bot = SqlGeneratorBot(
            ollama_url=st.session_state.ollama_url,
            model=st.session_state.model,
            schema=st.session_state.schema_content if st.session_state.schema_content else None
        )
        st.session_state.ollama_url_prev = st.session_state.ollama_url
        st.session_state.model_prev = st.session_state.model
        st.session_state.schema_prev = st.session_state.schema_content

def clear_response():
    """Clear the response text."""
    st.session_state.response_text = ""
    st.session_state.input_text = ""

def copy_to_clipboard(text):
    """Copy text to clipboard."""
    st.write(f'<script>navigator.clipboard.writeText({repr(text)});</script>', unsafe_allow_html=True)

# Function to check Ollama status
def check_ollama_status():
    """Check if Ollama is running and get available models."""
    try:
        response = requests.get(f"{st.session_state.ollama_url}/api/tags")
        if response.status_code == 200:
            models = response.json().get('models', [])
            return True, models
        return False, []
    except Exception:
        return False, []

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    st.session_state.ollama_url = st.text_input(
        "Ollama Server URL",
        value="http://localhost:11434",
        help="URL of your Ollama server"
    )
    
    # Add Ollama status check button
    if st.button("🔍 Check Ollama Status"):
        with st.spinner("Checking Ollama status..."):
            is_running, models = check_ollama_status()
            if is_running:
                st.success("✅ Ollama is running!")
                if models:
                    st.write("📚 Available models:")
                    for model in models:
                        st.write(f"- {model['name']} ({model['digest'][:8]})")
                else:
                    st.info("ℹ️ No models found. Try pulling one with:\n```bash\nollama pull llama3.2\n```")
            else:
                st.error("❌ Ollama is not running. Please start it with:\n```bash\nollama serve\n```")
    
    st.session_state.model = st.text_input(
        "Model Name",
        value="llama3.2",
        help="Name of the Ollama model to use (e.g., llama3.2, mistral, or custom model name)"
    )
    
    # Database Schema Upload
    st.markdown("### 📋 Database Schema")
    uploaded_file = st.file_uploader(
        "Upload your database schema (SQL, DDL, or text file)",
        type=['sql', 'ddl', 'txt', 'md'],
        help="Upload a file containing your database schema (CREATE TABLE statements, etc.) to provide context for SQL generation"
    )
    
    if uploaded_file is not None:
        # Read the uploaded file
        file_content = uploaded_file.read().decode('utf-8')
        if file_content != st.session_state.schema_content:
            st.session_state.schema_content = file_content
            st.success(f"✅ Schema loaded from {uploaded_file.name}")
            # Reinitialize bot with new schema
            initialize_bot()
    elif st.session_state.schema_content:
        st.info("📄 Schema is loaded. Upload a new file to replace it.")
        if st.button("🗑️ Clear Schema"):
            st.session_state.schema_content = ""
            initialize_bot()
            st.rerun()
    
    # Schema Preview
    if st.session_state.schema_content:
        with st.expander("📋 Schema Preview", expanded=False):
            st.code(st.session_state.schema_content[:1000] + ("..." if len(st.session_state.schema_content) > 1000 else ""), language="sql")
    
    st.session_state.temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.8,
        step=0.1,
        help="Higher values make responses more creative (default: 0.8)"
    )
    
    st.markdown("---")
    st.markdown("### About")
    st.markdown("""
    This bot generates optimized SQL queries using Ollama LLM
    using Ollama LLM.
    """)
    
    if st.button("🔄 Reset Bot"):
        st.session_state.bot = None
        st.success("Bot reset! Reinitializing...")
        initialize_bot()

# Main content
st.markdown("""
    <div class="main-header">
        <span class="header-icon">🤵</span>
        <span>Sql Generator Bot</span>
    </div>
""", unsafe_allow_html=True)
st.markdown('<p class="sub-header">Generate optimized SQL queries using Ollama LLM</p>', unsafe_allow_html=True)

# Schema status indicator
if st.session_state.schema_content:
    st.success("📋 Database schema is loaded and will be used for SQL generation")
else:
    st.info("💡 Upload a database schema in the sidebar for more accurate SQL generation")

# Initialize bot
initialize_bot()

# Input section
st.markdown("### 💬 Enter Your Question")
user_input = st.text_area(
    "Ask Sql Generator to generate an optimized SQL query...",
    value=st.session_state.input_text,
    height=150,
    placeholder="e.g., Generate an optimized SQL query to get the total sales by product category.",
    key="user_input"
)

# Button layout
col1, col2 = st.columns([2, 1])

with col1:
    submit_button = st.button("🚀 Submit", type="primary", use_container_width=True)

with col2:
    clear_button = st.button("🗑️ Clear", use_container_width=True)
    if clear_button:
        clear_response()
        st.rerun()

# Generate response
if submit_button and user_input.strip():
    with st.spinner("🤔 Sql Generator is generating the SQL query..."):
        try:
            response = st.session_state.bot.generate_response(
                user_input.strip(),
                temperature=st.session_state.temperature
            )
            st.session_state.response_text = response
            st.session_state.input_text = user_input  # Keep input text
        except ConnectionError as e:
            st.error(f"❌ Connection Error: {str(e)}")
            st.info("💡 Make sure Ollama is running. You can start it with: `ollama serve`")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.session_state.response_text = ""

# Display response
if st.session_state.response_text:
    st.markdown("### 📝 Response from Sql Generator")
    st.markdown('<div class="response-box">', unsafe_allow_html=True)
    st.markdown(st.session_state.response_text)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Copy functionality - display response in easily copyable text area
    st.markdown("---")
    col_copy1, col_copy2 = st.columns([3, 1])
    with col_copy1:
        st.markdown("### 📋 Copy Response")
    with col_copy2:
        if st.button("📋 Copy", key="copy_button", use_container_width=True):
            st.success("✅ Response is ready to copy below!")
    
    st.text_area(
        "Select all text and copy (Ctrl+A, then Ctrl+C / Cmd+C)",
        value=st.session_state.response_text,
        height=200,
        key="response_copy_area",
        label_visibility="collapsed"
    )

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>Powered by Ollama LLM | Sql Generator Bot</p>
    </div>
    """,
    unsafe_allow_html=True
)


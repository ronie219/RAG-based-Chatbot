"""
Streamlit frontend for the RAG-based chatbot.
Connects to Django REST API to send queries and display responses.
"""
import streamlit as st
import requests
import os
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
API_BASE_URL = os.environ.get('API_BASE_URL', 'http://localhost:8000')
API_ENDPOINT = f"{API_BASE_URL}/api/chat/"

# Page configuration
st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
    }
    .bot-message {
        background-color: #f5f5f5;
        margin-right: 20%;
    }
    .source-card {
        background-color: #fff3e0;
        padding: 0.5rem;
        border-radius: 0.25rem;
        margin-top: 0.5rem;
        font-size: 0.85rem;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'conversation_id' not in st.session_state:
        st.session_state.conversation_id = None
    if 'api_error' not in st.session_state:
        st.session_state.api_error = None


def send_message(message: str) -> Dict:
    """
    Send message to Django API and get response.
    
    Args:
        message: User's message
        
    Returns:
        API response dictionary
    """
    try:
        payload = {
            'message': message,
            'conversation_id': st.session_state.conversation_id
        }
        
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            timeout=60  # Increased timeout for LLM processing
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return {
                'error': f'API Error: {response.status_code}',
                'details': response.text
            }
            
    except requests.exceptions.ConnectionError:
        return {
            'error': 'Connection Error',
            'details': f'Could not connect to API at {API_BASE_URL}. Make sure the Django server is running.'
        }
    except requests.exceptions.Timeout:
        return {
            'error': 'Timeout Error',
            'details': 'The request took too long. The LLM might be processing a large query.'
        }
    except Exception as e:
        return {
            'error': 'Unexpected Error',
            'details': str(e)
        }


def display_message(message: str, is_user: bool = True, sources: List[Dict] = None):
    """
    Display a chat message.
    
    Args:
        message: Message text
        is_user: Whether the message is from user
        sources: Optional list of source documents
    """
    if is_user:
        st.markdown(f"""
            <div class="chat-message user-message">
                <strong>You:</strong><br>
                {message}
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="chat-message bot-message">
                <strong>Bot:</strong><br>
                {message}
            </div>
        """, unsafe_allow_html=True)
        
        if sources:
            with st.expander(f"📚 Sources ({len(sources)})"):
                for i, source in enumerate(sources, 1):
                    st.markdown(f"""
                        <div class="source-card">
                            <strong>Source {i}:</strong><br>
                            {source.get('content', '')[:300]}...
                            <br><small>Score: {source.get('score', 0):.4f}</small>
                        </div>
                    """, unsafe_allow_html=True)


def main():
    """Main application function."""
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">🤖 RAG-Based Chatbot</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        st.text_input("API URL", value=API_BASE_URL, disabled=True)
        st.markdown("---")
        st.header("ℹ️ About")
        st.info("""
        This is a RAG-based chatbot that:
        - Retrieves relevant information from a knowledge base
        - Uses an open-source LLM to generate responses
        - Provides source citations for transparency
        """)
        
        if st.button("🔄 Clear Conversation"):
            st.session_state.messages = []
            st.session_state.conversation_id = None
            st.session_state.api_error = None
            st.rerun()
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            display_message(
                msg['message'],
                is_user=msg['is_user'],
                sources=msg.get('sources')
            )
    
    # Chat input
    st.markdown("---")
    user_input = st.text_input(
        "Type your message:",
        key="user_input",
        placeholder="Ask me anything..."
    )
    
    col1, col2 = st.columns([1, 10])
    with col1:
        send_button = st.button("Send", type="primary")
    
    # Process user input
    if send_button and user_input:
        # Add user message to history
        st.session_state.messages.append({
            'message': user_input,
            'is_user': True
        })
        
        # Display user message
        display_message(user_input, is_user=True)
        
        # Show loading indicator
        with st.spinner("🤔 Thinking..."):
            # Send to API
            response = send_message(user_input)
        
        # Handle response
        if 'error' in response:
            error_msg = f"❌ {response['error']}: {response.get('details', 'Unknown error')}"
            st.error(error_msg)
            st.session_state.messages.append({
                'message': error_msg,
                'is_user': False
            })
        else:
            # Update conversation ID
            if response.get('conversation_id'):
                st.session_state.conversation_id = response['conversation_id']
            
            # Add bot response to history
            bot_response = response.get('response', 'No response received')
            sources = response.get('sources', [])
            
            st.session_state.messages.append({
                'message': bot_response,
                'is_user': False,
                'sources': sources
            })
            
            # Display bot response
            display_message(bot_response, is_user=False, sources=sources)
        
        # Rerun to update the UI
        st.rerun()
    
    # Display API connection status
    if st.session_state.api_error:
        st.error(f"⚠️ {st.session_state.api_error}")


if __name__ == "__main__":
    main()


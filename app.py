import streamlit as st
from agents import Agent, FileSearchTool, Runner, WebSearchTool
import asyncio
import os
from dotenv import load_dotenv, find_dotenv

# Load nearest .env (handles your "week 2/.env" layout)
load_dotenv(find_dotenv(), override=True)

# Load instruction prompt from file
def load_instructions():
    try:
        with open("prompt.txt", "r") as f:
            return f.read()
    except FileNotFoundError:
        st.error("❌ prompt.txt file not found. Using default instructions.")
        return """You are an experienced and knowledgeable yoga teacher. You provide accurate, helpful information about yoga practices, philosophy, poses, breathing techniques, and wellness. 

Always cite your sources and provide practical, safe guidance. When discussing physical practices, remind users to listen to their bodies and consult healthcare professionals for medical advice.

Be warm, encouraging, and mindful in your responses. Use yoga terminology appropriately but explain terms when needed."""

instructions = load_instructions()

# Page configuration
st.set_page_config(
    page_title="Yoga Teacher Assistant",
    page_icon="🧘‍♀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    .stTitle {
        color: #2c3e50;
        font-family: 'Georgia', serif;
        text-align: center;
        padding: 1rem 0;
    }
    .stMarkdown {
        font-family: 'Arial', sans-serif;
    }
    .css-1d391kg {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    div[data-testid="stChatMessage"] {
        background-color: #ffffff;
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .yoga-header {
        text-align: center;
        padding: 2rem 0 1rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .stChatInput {
        border-radius: 25px;
    }
    </style>
    """, unsafe_allow_html=True)

# Header with yoga theme
st.markdown("""
    <div class="yoga-header">
        <h1>🧘‍♀️ Your Personal Yoga Teacher 🕉️</h1>
        <p>Find inner peace through knowledge and practice</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("### Ask me anything about yoga - poses, philosophy, breathing techniques, and more!")

# Get API credentials
api_key = os.environ.get("OPENAI_API_KEY")
vector_store_id = os.environ.get("VECTOR_STORE_ID")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "use_web_search" not in st.session_state:
    st.session_state.use_web_search = True
if "use_file_search" not in st.session_state:
    st.session_state.use_file_search = True

# Sidebar with yoga-themed styling
with st.sidebar:
    st.markdown("### 🌟 Settings")
    
    st.markdown("---")
    
    # Tool selection section
    st.markdown("#### 📚 Knowledge Sources")
    st.caption("Choose where to search for answers")
    
    web_search = st.checkbox(
        "🌐 Web Search", 
        value=st.session_state.use_web_search,
        help="Search the internet for current yoga information"
    )
    
    file_search = st.checkbox(
        "📖 Yoga Library", 
        value=st.session_state.use_file_search,
        help="Search uploaded yoga documents and books"
    )
    
    # Update session state
    st.session_state.use_web_search = web_search
    st.session_state.use_file_search = file_search
    
    # Validation message
    if not web_search and not file_search:
        st.error("⚠️ Please select at least one source")
    else:
        sources = []
        if web_search:
            sources.append("Web")
        if file_search:
            sources.append("Library")
        st.success(f"✓ Using: {', '.join(sources)}")
    
    st.markdown("---")
    
    # Conversation management
    st.markdown("#### 💬 Conversation")
    
    if st.button("🔄 Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    # Display message count
    if st.session_state.messages:
        st.caption(f"Messages: {len(st.session_state.messages)}")
    
    st.markdown("---")
    
    # Info section
    st.markdown("#### ℹ️ About")
    st.info("""
    **Your Yoga Guide**
    
    I can help you with:
    - 🧘 Yoga poses & sequences
    - 🫁 Breathing techniques
    - 🧠 Meditation practices
    - 📚 Yoga philosophy
    - 💪 Practice tips
    - 🌱 Wellness advice
    """)
    
    # Connection status
    st.markdown("---")
    st.markdown("#### 🔌 Status")
    if api_key and vector_store_id:
        st.success("✓ Connected")
    else:
        st.error("✗ Missing credentials")

# Function to create agent with current tool selection
def create_yoga_agent():
    tools = []
    
    if st.session_state.use_web_search:
        tools.append(WebSearchTool())
        
    if st.session_state.use_file_search:
        tools.append(FileSearchTool(
            max_num_results=3,
            vector_store_ids=[vector_store_id],
        ))
    
    return Agent(
        name="Yoga Teacher",
        instructions=instructions,
        tools=tools,
    )

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🧘‍♀️" if message["role"] == "assistant" else "🙏"):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("🙏 Ask your yoga question here..."):
    # Validate credentials
    if not api_key:
        st.error("❌ Missing OpenAI API Key. Please check your .env file.")
        st.stop()
    
    if not vector_store_id:
        st.error("❌ Missing Vector Store ID. Please check your .env file.")
        st.stop()
    
    # Validate at least one tool is selected
    if not st.session_state.use_web_search and not st.session_state.use_file_search:
        st.error("❌ Please select at least one knowledge source in the sidebar.")
        st.stop()
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user", avatar="🙏"):
        st.markdown(prompt)
    
    # Display assistant response
    with st.chat_message("assistant", avatar="🧘‍♀️"):
        with st.spinner("🕉️ Contemplating your question..."):
            try:
                # Create agent with current tool selection
                agent = create_yoga_agent()
                
                # Build conversation history for context
                conversation_history = "\n\n".join([
                    f"{'User' if msg['role'] == 'user' else 'Assistant'}: {msg['content']}"
                    for msg in st.session_state.messages[:-1]  # Exclude the current message
                ])
                
                # Add context to the prompt if there's history
                if conversation_history:
                    enhanced_prompt = f"Previous conversation:\n{conversation_history}\n\nCurrent question: {prompt}"
                else:
                    enhanced_prompt = prompt
                
                # Run agent asynchronously
                result = asyncio.run(Runner.run(agent, enhanced_prompt))
                
                # Display response
                response = result.final_output
                st.markdown(response)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                error_msg = f"🚫 An error occurred: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": f"I apologize, but I encountered an error. Please try again. Error: {str(e)}"})

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #7f8c8d; font-size: 0.9rem;'>🕉️ Namaste - May your practice bring you peace and strength 🕉️</p>", 
    unsafe_allow_html=True
)
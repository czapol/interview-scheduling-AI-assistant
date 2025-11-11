import streamlit as st
from agents import Agent, FileSearchTool, Runner, WebSearchTool
from agents.mcp import MCPServerSse
from openai import OpenAI
import asyncio
import os
import io
from dotenv import load_dotenv, find_dotenv

# Load nearest .env
load_dotenv(find_dotenv(), override=True)

# Load instruction prompt from file
def load_instructions():
    try:
        with open("prompt.txt", "r") as f:
            return f.read()
    except FileNotFoundError:
        st.warning("⚠️ prompt.txt file not found. Using default instructions.")
        return """You are an intelligent scheduling assistant. Your primary responsibilities are:

1. **Meeting Scheduling**: Analyze uploaded documents (calendars, schedules, availability) to find optimal meeting times
2. **Email Drafting**: Create professional emails for meeting invitations, confirmations, and follow-ups
3. **Context Understanding**: Use all available information to make informed scheduling decisions

When scheduling meetings:
- Check availability from uploaded documents
- Propose multiple time options when possible
- Consider time zones if mentioned
- Include all necessary meeting details (date, time, duration, location/link)

When drafting emails:
- Use professional tone
- Include clear subject lines
- Provide all relevant meeting information
- Add calendar invites when appropriate
- Be concise and courteous

Always cite your sources when referencing availability or schedule information."""

instructions = load_instructions()

# Page configuration
st.set_page_config(
    page_title="AI Scheduling Assistant",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional UI
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stTitle {
        color: #1a1a1a;
        font-family: 'Segoe UI', sans-serif;
        font-weight: 600;
    }
    div[data-testid="stChatMessage"] {
        background-color: #ffffff;
        border-radius: 8px;
        padding: 1.25rem;
        margin: 0.75rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        border-left: 3px solid #0066cc;
    }
    div[data-testid="stChatMessage"][data-testid*="user"] {
        border-left: 3px solid #28a745;
    }
    .scheduler-header {
        background: linear-gradient(135deg, #0066cc 0%, #004c99 100%);
        color: white;
        padding: 2.5rem 2rem;
        border-radius: 8px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .scheduler-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 600;
    }
    .scheduler-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.95;
    }
    .stButton>button {
        border-radius: 6px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    .stCheckbox {
        padding: 0.5rem 0;
    }
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 4px solid #0066cc;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    .status-connected {
        background-color: #d4edda;
        color: #155724;
    }
    .status-disconnected {
        background-color: #f8d7da;
        color: #721c24;
    }
    </style>
    """, unsafe_allow_html=True)

# Header
st.markdown("""
    <div class="scheduler-header">
        <h1>📅 AI Scheduling Assistant</h1>
        <p>Intelligent meeting coordination and email management powered by AI</p>
    </div>
    """, unsafe_allow_html=True)

# Get API credentials
api_key = os.environ.get("OPENAI_API_KEY")
vector_store_id = os.environ.get("VECTOR_STORE_ID")
mcp_calendar_url = os.environ.get("MCP_CALENDAR_URL")

# Initialize OpenAI client
client = OpenAI(api_key=api_key)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "use_web_search" not in st.session_state:
    st.session_state.use_web_search = False
if "use_file_search" not in st.session_state:
    st.session_state.use_file_search = True
if "use_mcp_calendar" not in st.session_state:
    st.session_state.use_mcp_calendar = True
if "vector_store_id" not in st.session_state:
    st.session_state.vector_store_id = vector_store_id

# Sidebar
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")
    
    # Vector Store Management
    st.markdown("### 🗄️ Vector Store")
    
    # Display current vector store
    if st.session_state.vector_store_id:
        st.success(f"✅ Connected: `{st.session_state.vector_store_id[:20]}...`")
    else:
        st.warning("⚠️ No vector store selected")
    
    # Create new vector store
    with st.expander("Create New Vector Store"):
        vs_name = st.text_input("Vector store name", "scheduling-docs")
        if st.button("Create Store", use_container_width=True):
            try:
                vs = client.vector_stores.create(name=vs_name)
                st.session_state.vector_store_id = vs.id
                # Update environment variable for the session
                os.environ["VECTOR_STORE_ID"] = vs.id
                st.success(f"Created: {vs.id}")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    st.markdown("---")
    
    # Knowledge Sources
    st.markdown("### 📚 Knowledge Sources")
    
    mcp_calendar = st.checkbox(
        "📅 Google Tools (MCP)", 
        value=st.session_state.use_mcp_calendar,
        help="Access and manage Google Calendar events"
    )
    
    file_search = st.checkbox(
        "📁 Document Search", 
        value=st.session_state.use_file_search,
        help="Search uploaded schedules, calendars, and documents"
    )
    
    web_search = st.checkbox(
        "🌐 Web Search", 
        value=st.session_state.use_web_search,
        help="Search the web for additional information"
    )
    
    # Update session state
    st.session_state.use_mcp_calendar = mcp_calendar
    st.session_state.use_web_search = web_search
    st.session_state.use_file_search = file_search
    
    # Validation
    if not mcp_calendar and not web_search and not file_search:
        st.error("⚠️ Select at least one source")
    else:
        active_sources = []
        if mcp_calendar:
            active_sources.append("Calendar")
        if file_search:
            active_sources.append("Documents")
        if web_search:
            active_sources.append("Web")
        st.success(f"✅ Active: {', '.join(active_sources)}")
    
    st.markdown("---")
    
    # Document Upload Section
    st.markdown("### 📤 Upload Documents")
    st.caption("Upload schedules, calendars, or availability documents")
    
    uploaded_files = st.file_uploader(
        "Choose files",
        accept_multiple_files=True,
        type=['pdf', 'txt', 'docx', 'csv', 'xlsx', 'md', 'html'],
        help="Upload documents to analyze for scheduling",
        label_visibility="collapsed",
        key="file_uploader"
    )
    
    if uploaded_files and st.session_state.vector_store_id:
        if st.button("📥 Upload to Vector Store", use_container_width=True, type="primary"):
            with st.spinner("Uploading & indexing..."):
                try:
                    # Convert Streamlit UploadedFile to BytesIO with name attribute
                    streams = []
                    for u in uploaded_files:
                        bio = io.BytesIO(u.getvalue())
                        bio.name = u.name  # SDK uses this as the filename
                        streams.append(bio)
                    
                    batch = client.vector_stores.file_batches.upload_and_poll(
                        vector_store_id=st.session_state.vector_store_id,
                        files=streams
                    )
                    st.success(f"✅ Upload status: {batch.status}")
                    st.success(f"Uploaded {len(streams)} file(s)")
                except Exception as e:
                    st.error(f"Upload error: {str(e)}")
    elif uploaded_files and not st.session_state.vector_store_id:
        st.warning("⚠️ Create a vector store first")
    
    st.markdown("---")
    
    # File Management
    st.markdown("### 📋 Manage Files")
    
    if st.session_state.vector_store_id:
        try:
            files_page = client.vector_stores.files.list(
                vector_store_id=st.session_state.vector_store_id,
                limit=100
            )
            files = list(files_page.data)
            
            if files:
                st.metric("Files in Store", len(files))
                
                with st.expander("View & Delete Files"):
                    # Create a mapping of file IDs to names
                    file_options = {}
                    for f in files:
                        try:
                            file_info = client.files.retrieve(f.id)
                            file_options[f.id] = file_info.filename
                        except:
                            file_options[f.id] = f.id[:20] + "..."
                    
                    selected_files = st.multiselect(
                        "Select files to delete",
                        options=list(file_options.keys()),
                        format_func=lambda fid: file_options[fid]
                    )
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("Remove from Store", disabled=not selected_files):
                            for fid in selected_files:
                                try:
                                    client.vector_stores.files.delete(
                                        vector_store_id=st.session_state.vector_store_id,
                                        file_id=fid
                                    )
                                except Exception as e:
                                    st.error(f"Error: {str(e)}")
                            st.success(f"Removed {len(selected_files)} file(s)")
                            st.rerun()
                    
                    with col2:
                        if st.button("Delete Permanently", disabled=not selected_files, type="secondary"):
                            for fid in selected_files:
                                try:
                                    client.files.delete(fid)
                                except Exception as e:
                                    st.error(f"Error: {str(e)}")
                            st.warning(f"Deleted {len(selected_files)} file(s)")
                            st.rerun()
                
                # Purge all files
                if st.button("🗑️ Purge All Files", use_container_width=True, type="secondary"):
                    with st.spinner("Purging all files..."):
                        for f in files:
                            try:
                                client.files.delete(f.id)
                            except:
                                pass
                    st.success("All files purged")
                    st.rerun()
            else:
                st.info("No files in vector store")
        except Exception as e:
            st.error(f"Error loading files: {str(e)}")
    else:
        st.warning("No vector store connected")
    
    st.markdown("---")
    
    # Conversation Management
    st.markdown("### 💬 Conversation")
    
    if st.session_state.messages:
        st.metric("Messages", len(st.session_state.messages))
    
    if st.button("🔄 Clear History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    
    # Features
    st.markdown("### ✨ Capabilities")
    st.markdown("""
    - 📅 Google Calendar integration
    - 🔄 CRUD operations for events
    - 📧 Professional email drafting
    - 🔍 Document analysis
    - ⏰ Time zone handling
    - 📊 Availability checking
    """)
    
    st.markdown("---")
    
    # System Status
    st.markdown("### 🔌 System Status")
    
    if api_key:
        st.markdown('<span class="status-badge status-connected">🟢 API Connected</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-badge status-disconnected">🔴 API Disconnected</span>', unsafe_allow_html=True)
    
    st.caption("")
    
    if st.session_state.vector_store_id:
        st.markdown('<span class="status-badge status-connected">🟢 Vector Store Ready</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-badge status-disconnected">🔴 No Vector Store</span>', unsafe_allow_html=True)
    
    st.caption("")
    
    # MCP connection status is dynamic - we connect fresh each time
    if st.session_state.use_mcp_calendar and mcp_calendar_url:
        st.markdown('<span class="status-badge status-connected">🟢 Calendar Enabled</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-badge status-disconnected">🔴 Calendar Disabled</span>', unsafe_allow_html=True)

# Function to run async agent with MCP support
async def run_agent_with_mcp(prompt_text, use_mcp):
    """Run the agent in a single async context"""
    mcp_server = None
    
    try:
        # Initialize MCP server if needed
        if use_mcp:
            mcp_server = MCPServerSse(
                params={"url": mcp_calendar_url},
                cache_tools_list=True
            )
            await mcp_server.connect()
        
        # Build tools list
        tools = []
        mcp_servers = []
        
        if mcp_server:
            mcp_servers.append(mcp_server)
        
        if st.session_state.use_web_search:
            tools.append(WebSearchTool())
            
        if st.session_state.use_file_search and st.session_state.vector_store_id:
            tools.append(FileSearchTool(
                max_num_results=5,
                vector_store_ids=[st.session_state.vector_store_id],
            ))
        
        # Create agent
        agent = Agent(
            name="Scheduling Assistant",
            instructions=instructions,
            tools=tools,
            mcp_servers=mcp_servers if mcp_servers else None,
        )
        
        # Run agent
        result = await Runner.run(agent, prompt_text)
        
        return result.final_output
        
    finally:
        # Clean up MCP connection
        if mcp_server:
            try:
                await mcp_server.cleanup()
            except:
                pass

# Main content area
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h4>📅 Manage Calendar</h4>
        <p style="margin: 0; color: #666; font-size: 0.9rem;">Create, update, and delete Google Calendar events</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <h4>📧 Draft Emails</h4>
        <p style="margin: 0; color: #666; font-size: 0.9rem;">Generate professional meeting invitations</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <h4>📊 Check Availability</h4>
        <p style="margin: 0; color: #666; font-size: 0.9rem;">Review schedules and find optimal meeting times</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🤖" if message["role"] == "assistant" else "👤"):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("💬 Ask me to schedule a meeting, check calendar, or draft an email..."):
    # Validate credentials
    if not api_key:
        st.error("❌ Missing OpenAI API Key. Please check your .env file.")
        st.stop()
    
    if not st.session_state.vector_store_id and st.session_state.use_file_search:
        st.error("❌ Missing Vector Store ID. Please create a vector store first.")
        st.stop()
    
    # Validate at least one tool is selected
    if not st.session_state.use_mcp_calendar and not st.session_state.use_web_search and not st.session_state.use_file_search:
        st.error("❌ Please select at least one knowledge source in the sidebar.")
        st.stop()
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)
    
    # Display assistant response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🔄 Processing your request..."):
            try:
                # Build conversation history for context
                conversation_history = "\n\n".join([
                    f"{'User' if msg['role'] == 'user' else 'Assistant'}: {msg['content']}"
                    for msg in st.session_state.messages[:-1]
                ])
                
                # Add context to the prompt if there's history
                if conversation_history:
                    enhanced_prompt = f"Previous conversation:\n{conversation_history}\n\nCurrent request: {prompt}"
                else:
                    enhanced_prompt = prompt
                
                # Run agent with MCP in single async context
                response = asyncio.run(run_agent_with_mcp(
                    enhanced_prompt, 
                    st.session_state.use_mcp_calendar
                ))
                
                # Display response
                st.markdown(response)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                error_msg = f"❌ An error occurred: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": f"I apologize, but I encountered an error. Please try again. Error: {str(e)}"})

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #6c757d; font-size: 0.9rem;'>⚡ Powered by OpenAI | Built with Streamlit | © 2024 AI Scheduling Assistant</p>", 
    unsafe_allow_html=True
)
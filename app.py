import streamlit as st
import os
import shutil
import tempfile
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama

# ==============================================================================
# 🚨 INTENTIONAL DEPRECATED IMPORT ERROR FOR YOUTUBE VIDEO 🚨
# ==============================================================================
# In LangChain v0.1.0+, vector stores were moved out of the core 'langchain'
# package to 'langchain_community.vectorstores' or 'langchain_chroma'.
# This direct import will fail on modern installations, raising an ImportError!
from langchain_community.vectorstores import Chroma
# ==============================================================================

# Database Persistence Path
DB_DIR = "./chroma_db"
TEMP_DIR = "./temp_pdfs"

# Page configurations
st.set_page_config(
    page_title="EduQuery - Local RAG Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium CSS for Dark Theme & Glassmorphism Aesthetics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    /* Global styling and typography overrides */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* Main container styling */
    .stApp {
        background: radial-gradient(circle at 90% 10%, rgba(99, 102, 241, 0.15), transparent 600px),
                    radial-gradient(circle at 10% 90%, rgba(188, 140, 255, 0.12), transparent 600px),
                    #0B0F19 !important;
        color: #F3F4F6 !important;
    }
    
    /* Header layout styling */
    .hero-container {
        text-align: center;
        padding: 2.2rem 1.5rem;
        margin-bottom: 2rem;
        background: rgba(17, 24, 39, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 20px;
        backdrop-filter: blur(12px);
        box-shadow: 0 10px 30px 0 rgba(0, 0, 0, 0.25);
    }
    .status-badge {
        display: inline-block;
        padding: 0.3rem 0.85rem;
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.25);
        color: #34D399;
        border-radius: 30px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        margin-bottom: 0.85rem;
        text-transform: uppercase;
    }
    .main-title {
        font-size: 3.25rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em !important;
        background: linear-gradient(135deg, #6366F1 0%, #A855F7 50%, #06B6D4 100%);
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        margin: 0 !important;
        line-height: 1.15 !important;
    }
    .subtitle {
        color: #9CA3AF !important;
        font-size: 1.05rem !important;
        margin-top: 0.65rem !important;
        margin-bottom: 0 !important;
        font-weight: 400 !important;
    }

    /* Glassmorphism Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(11, 15, 25, 0.85) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
        backdrop-filter: blur(20px);
    }
    [data-testid="stSidebar"] h3 {
        color: #F3F4F6 !important;
        font-weight: 700 !important;
        font-size: 1.25rem !important;
    }
    
    /* Premium glass cards for content */
    .glass-card {
        background: rgba(22, 30, 49, 0.45) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        padding: 1.5rem !important;
        margin-bottom: 1.25rem !important;
        backdrop-filter: blur(12px) saturate(180%) !important;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2) !important;
        transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.25s ease !important;
    }
    .glass-card:hover {
        transform: translateY(-2px);
        border-color: rgba(99, 102, 241, 0.25) !important;
        box-shadow: 0 12px 40px 0 rgba(99, 102, 241, 0.12) !important;
    }

    /* Custom Streamlit Buttons Styles */
    div.stButton > button {
        background: rgba(30, 41, 59, 0.55) !important;
        color: #E2E8F0 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1.25rem !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    div.stButton > button:hover {
        background: rgba(30, 41, 59, 0.95) !important;
        border-color: #6366F1 !important;
        color: #FFFFFF !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2) !important;
    }
    div.stButton > button:active {
        transform: translateY(0);
    }
    
    /* Highlight/Primary styled buttons */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35) !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.55) !important;
        transform: translateY(-2px);
    }

    /* Native Chat Message container tweaks */
    div[data-testid="stChatMessage"] {
        background-color: rgba(22, 30, 49, 0.35) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 16px !important;
        padding: 1.1rem 1.3rem !important;
        margin-bottom: 1.1rem !important;
        backdrop-filter: blur(8px) !important;
        transition: border-color 0.25s ease !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08) !important;
    }
    div[data-testid="stChatMessage"]:hover {
        border-color: rgba(99, 102, 241, 0.2) !important;
    }

    /* Reference Sources Styling */
    .sources-title {
        font-size: 0.78rem;
        font-weight: 700;
        color: #818CF8;
        margin-top: 1.2rem;
        margin-bottom: 0.6rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    .sources-container {
        display: flex;
        flex-direction: column;
        gap: 0.75rem;
        margin-top: 0.5rem;
    }
    .source-card {
        background: rgba(17, 24, 39, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 0.8rem 1.1rem;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .source-card:hover {
        border-color: rgba(99, 102, 241, 0.35);
        background: rgba(17, 24, 39, 0.7);
        transform: translateX(4px);
    }
    .source-card-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.4rem;
    }
    .source-icon {
        font-size: 0.95rem;
    }
    .source-name {
        font-size: 0.85rem;
        font-weight: 600;
        color: #E5E7EB;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 70%;
    }
    .source-page {
        font-size: 0.72rem;
        color: #6366F1;
        background: rgba(99, 102, 241, 0.12);
        border: 1px solid rgba(99, 102, 241, 0.2);
        padding: 0.15rem 0.45rem;
        border-radius: 4px;
        font-weight: 600;
        margin-left: auto;
    }
    .source-text {
        font-size: 0.8rem;
        color: #9CA3AF;
        font-style: italic;
        line-height: 1.45;
        border-left: 2px solid rgba(255, 255, 255, 0.08);
        padding-left: 0.6rem;
    }

    /* Quiz Question Cards */
    .quiz-question-card {
        background: rgba(22, 30, 49, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        transition: border-color 0.2s ease;
    }
    .quiz-question-card:hover {
        border-color: rgba(168, 85, 247, 0.3);
    }
    .quiz-question-header {
        font-size: 0.72rem;
        font-weight: 700;
        color: #A855F7;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.4rem;
    }
    .quiz-question-body {
        font-size: 1rem;
        color: #F3F4F6;
        line-height: 1.5;
    }
    
    /* Info Hero Card */
    .info-hero {
        display: flex;
        align-items: center;
        gap: 1.5rem;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.08), rgba(168, 85, 247, 0.08));
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.85rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
    }
    .info-hero-icon {
        font-size: 2.2rem;
        background: rgba(255, 255, 255, 0.04);
        padding: 0.75rem;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.03);
    }
    .info-hero-text h4 {
        margin: 0 0 0.25rem 0;
        color: #F3F4F6;
        font-size: 1.15rem;
        font-weight: 700;
    }
    .info-hero-text p {
        margin: 0;
        color: #9CA3AF;
        font-size: 0.88rem;
        line-height: 1.5;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #0B0F19;
    }
    ::-webkit-scrollbar-thumb {
        background: #1E293B;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #334155;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# HELPER FUNCTIONS FOR RAG PIPELINE
# ------------------------------------------------------------------------------

def get_embeddings():
    """Load local HuggingFace embeddings."""
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def get_vector_store():
    """Initialize or load the local Chroma vector store."""
    embeddings = get_embeddings()
    if os.path.exists(DB_DIR) and len(os.listdir(DB_DIR)) > 0:
        return Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    return None

def process_uploaded_files(uploaded_files):
    """Processes uploaded PDF documents, splits them, and stores in local ChromaDB."""
    # Ensure temporary directories exist
    if not os.path.exists(TEMP_DIR):
        os.makedirs(TEMP_DIR)
        
    documents = []
    
    # Save all uploaded files to temp folder and load them
    for uploaded_file in uploaded_files:
        temp_path = os.path.join(TEMP_DIR, uploaded_file.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
            
        # Load PDF using LangChain PDF Loader
        loader = PyPDFLoader(temp_path)
        documents.extend(loader.load())
    
    # Split text into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    
    # Create and persist the Chroma database
    embeddings = get_embeddings()
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_DIR
    )
    vector_store.persist()
    
    # Clean up temp folder
    shutil.rmtree(TEMP_DIR)
    return len(chunks)

def clear_database():
    """Clear local database directory."""
    import gc
    
    # 1. Try to load the vector store and delete the collection using Chroma API
    if os.path.exists(DB_DIR) and len(os.listdir(DB_DIR)) > 0:
        try:
            vs = get_vector_store()
            if vs is not None:
                vs.delete_collection()
        except Exception:
            pass
            
    # 2. Force garbage collection to release lingering SQLite/HNSW file handles
    gc.collect()
    
    # 3. Attempt to delete the directory, catching locks gracefully on Windows
    if os.path.exists(DB_DIR):
        try:
            shutil.rmtree(DB_DIR)
        except PermissionError:
            # If Windows still holds a lock, we fail silently since the
            # collection was already deleted (the DB is now logically empty)
            pass
            
    st.session_state.clear()
    st.rerun()

# ------------------------------------------------------------------------------
# INITIALIZE STATE
# ------------------------------------------------------------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []

if "quiz_generated" not in st.session_state:
    st.session_state.quiz_generated = False

if "quiz_feedback" not in st.session_state:
    st.session_state.quiz_feedback = ""

# ------------------------------------------------------------------------------
# SIDEBAR CONTROL PANEL
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🛠️ Control Panel")
    
    # Mode selector
    app_mode = st.radio(
        "Select Operation Mode:",
        ["💬 Chat Assistant", "📝 Exam Quizzer"],
        index=0
    )
    
    st.markdown("---")
    
    # File Uploader
    st.markdown("### 📂 Upload University Notes")
    uploaded_files = st.file_uploader(
        "Upload PDF files:",
        type=["pdf"],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        if st.button("⚡ Index Notes", use_container_width=True):
            with st.spinner("Processing PDF notes locally (splitting & embedding)..."):
                try:
                    num_chunks = process_uploaded_files(uploaded_files)
                    st.success(f"Success! Processed {len(uploaded_files)} PDF(s) into {num_chunks} vector chunks.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error during indexing: {e}")
                    
    st.markdown("---")
    
    # DB Status Check
    db_exists = os.path.exists(DB_DIR) and len(os.listdir(DB_DIR)) > 0
    st.markdown("### 📊 Local Database Status")
    if db_exists:
        st.markdown("🟢 **Status:** Active & Persisted")
        st.markdown(f"📍 **Location:** `{DB_DIR}`")
        if st.button("🗑️ Clear Database", use_container_width=True):
            clear_database()
    else:
        st.markdown("🔴 **Status:** Empty Database")
        st.markdown("Upload and index some files to start.")

# ------------------------------------------------------------------------------
# MAIN INTERFACE
# ------------------------------------------------------------------------------

# Header
st.markdown("""
<div class="hero-container">
    <div class="status-badge">🟢 100% Offline</div>
    <h1 class="main-title">EduQuery AI</h1>
    <p class="subtitle">Your premium offline university assistant powered by local RAG & Llama 3.1</p>
</div>
""", unsafe_allow_html=True)

# Check if we have active notes loaded
vector_store = None
if db_exists:
    try:
        vector_store = get_vector_store()
    except Exception as e:
        st.error(f"Failed to load local vector database: {e}")

if not db_exists:
    st.info("👋 Welcome! Please upload and index your university PDF notes in the sidebar to begin using the local AI assistant.")
else:
    # --------------------------------------------------------------------------
    # MODE 1: CHAT ASSISTANT
    # --------------------------------------------------------------------------
    if app_mode == "💬 Chat Assistant":
        st.markdown("### 💬 Ask Questions About Your Notes")
        
        # Display conversation history
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                
                # Show sources if available
                if msg["role"] == "assistant" and "sources" in msg and msg["sources"]:
                    sources_html = "<div class='sources-title'>📚 Reference Sources</div><div class='sources-container'>"
                    for idx, src in enumerate(msg["sources"]):
                        sources_html += (
                            f"<div class='source-card'>"
                            f"<div class='source-card-header'>"
                            f"<span class='source-icon'>📄</span>"
                            f"<span class='source-name'>{src['source']}</span>"
                            f"<span class='source-page'>Page {src['page']}</span>"
                            f"</div>"
                            f"<div class='source-text'>{src['text']}</div>"
                            f"</div>"
                        )
                    sources_html += "</div>"
                    st.markdown(sources_html, unsafe_allow_html=True)
        
        # User input query
        user_query = st.chat_input("Ask a question about the uploaded lectures...")
        
        if user_query:
            # Display user message immediately
            with st.chat_message("user"):
                st.markdown(user_query)
            
            # Retrieve relevant document chunks
            with st.spinner("Searching document database locally..."):
                retriever = vector_store.as_retriever(search_kwargs={"k": 4})
                relevant_docs = retriever.invoke(user_query)
                
                # Construct RAG context
                context = "\n\n".join([doc.page_content for doc in relevant_docs])
                sources = []
                for doc in relevant_docs:
                    src_metadata = doc.metadata
                    sources.append({
                        "source": os.path.basename(src_metadata.get("source", "Unknown file")),
                        "page": src_metadata.get("page", 0) + 1,  # 0-indexed in PyPDF, make 1-indexed
                        "text": doc.page_content[:300] + "..."
                    })
                    
            # Generate local response using Ollama
            with st.spinner("Generating response using local Llama 3..."):
                # Setup prompt template
                system_prompt = (
                    f"You are a helpful university tutor AI. Answer the student's question based strictly on the provided course notes context. "
                    f"If you do not know the answer based on the notes, say that you cannot find the answer in the uploaded files. Keep your explanation academic and clear.\n\n"
                    f"Notes Context:\n{context}\n\n"
                )
                
                # Build conversation list for Ollama
                messages = [{"role": "system", "content": system_prompt}]
                
                # Append past session context (last 3 exchanges to limit token bloating)
                for past_msg in st.session_state.chat_history[-6:]:
                    messages.append({"role": past_msg["role"], "content": past_msg["content"]})
                    
                messages.append({"role": "user", "content": user_query})
                
                try:
                    # Query Llama 3.1 locally via Ollama API
                    llm = Ollama(model="llama3.1", temperature=0.3)
                    
                    # Construct query string
                    ollama_prompt = f"{system_prompt}\n\nStudent Question: {user_query}\nAnswer:"
                    ai_response = llm.invoke(ollama_prompt)
                    
                    # Update session state history
                    st.session_state.chat_history.append({"role": "user", "content": user_query})
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": ai_response,
                        "sources": sources
                    })
                    
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to communicate with local Ollama Llama 3.1: {e}")
                    st.info("💡 Please verify that Ollama is running (`ollama serve`) and you have pulled llama3.1 (`ollama pull llama3.1`).")
                    
    # --------------------------------------------------------------------------
    # MODE 2: EXAM QUIZZER
    elif app_mode == "📝 Exam Quizzer":
        st.markdown("""
        <div class="info-hero">
            <span class="info-hero-icon">🎓</span>
            <div class="info-hero-text">
                <h4>Course Exam Generator & Grader</h4>
                <p>The AI will scan your indexed lecture notes and generate a set of custom, conceptual exam questions. Write your answers, and the AI Professor will grade your performance!</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action button to trigger generation
        if st.button("✨ Generate AI Exam", type="primary", use_container_width=True):
            with st.spinner("Scanning notes and designing exam questions..."):
                # Retrieve random samples or top relevant chunks to give context
                retriever = vector_store.as_retriever(search_kwargs={"k": 6})
                # Search using broad academic terms to get varying context
                sample_docs = retriever.invoke("key concepts theory definitions formulas summary")
                context = "\n\n".join([doc.page_content for doc in sample_docs])
                
                try:
                    llm = Ollama(model="llama3.1", temperature=0.7)
                    quiz_prompt = (
                        f"You are a university professor. Based on the following notes context, generate exactly 3 distinct, challenging "
                        f"open-ended exam questions to test the student's deep conceptual understanding. "
                        f"Separate the questions by a special delimiter '---QUESTION---' so I can parse them. "
                        f"Do not include introductory or concluding text, only the questions formatted exactly like this:\n"
                        f"Question 1 content\n---QUESTION---\nQuestion 2 content\n---QUESTION---\nQuestion 3 content\n\n"
                        f"Notes Context:\n{context}"
                    )
                    
                    raw_quiz = llm.invoke(quiz_prompt)
                    
                    # Parse the questions
                    parsed_qs = [q.strip() for q in raw_quiz.split("---QUESTION---") if q.strip()]
                    # Ensure we have exactly 3 questions
                    st.session_state.quiz_questions = parsed_qs[:3]
                    st.session_state.quiz_generated = True
                    st.session_state.quiz_feedback = ""
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Failed to generate exam questions: {e}")
                    st.info("💡 Make sure Ollama is running and Llama 3.1 is downloaded.")
        
        # Display the exam if generated
        if st.session_state.quiz_generated and st.session_state.quiz_questions:
            st.markdown("---")
            st.markdown("<h3 style='text-align: center; color: #A855F7; margin-bottom: 1.5rem;'>📝 Course Self-Assessment Exam</h3>", unsafe_allow_html=True)
            
            # Form for user answers
            with st.form("exam_form"):
                user_answers = []
                for idx, question in enumerate(st.session_state.quiz_questions):
                    st.markdown(f"""
                    <div class="quiz-question-card">
                        <div class="quiz-question-header">Question {idx+1}</div>
                        <div class="quiz-question-body">{question}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    ans = st.text_area(f"Your Answer for Q{idx+1}:", key=f"ans_{idx}", height=120, label_visibility="collapsed")
                    user_answers.append(ans)
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                submit_exam = st.form_submit_button("📤 Submit & Grade Exam", use_container_width=True)
                
                if submit_exam:
                    with st.spinner("AI Professor is grading your answers..."):
                        # Retrieve documents again for grading verification
                        retriever = vector_store.as_retriever(search_kwargs={"k": 5})
                        grading_context = ""
                        for q in st.session_state.quiz_questions:
                            docs = retriever.invoke(q)
                            grading_context += "\n\n".join([d.page_content for d in docs])
                            
                        # Build grading prompt
                        grading_block = ""
                        for i, (q, a) in enumerate(zip(st.session_state.quiz_questions, user_answers)):
                            grading_block += f"Question {i+1}: {q}\nStudent Answer: {a}\n\n"
                            
                        prof_prompt = (
                            f"You are a rigorous, fair university professor grading a conceptual exam. "
                            f"Grade the student's answers based strictly on the provided 'Course Notes Context' below.\n\n"
                            f"GRADING RULES:\n"
                            f"1. For each question, assign a score out of 10. Be fair but strict: full marks (9-10/10) only for complete, accurate explanations. Partial marks (1-8/10) for partially correct/incomplete answers. 0/10 for wrong answers.\n"
                            f"2. CRITICAL: If a student's answer is empty, blank, or consists only of whitespace/generic fillers (like 'I don't know', '.', etc.), you MUST assign a score of 0/10 and state that no answer was provided.\n"
                            f"3. Do not invent or assume student answers. Grade only what is explicitly written.\n\n"
                            f"FORMATTING INSTRUCTIONS:\n"
                            f"- You MUST format your entire response in clean, premium HTML. Do NOT use any Markdown formatting (no **, *, -, or ###).\n"
                            f"- Structure your review using HTML tags: <h4 style='color: #A855F7; margin-top: 1.25rem;'>Question X: ...</h4>, <p>, <ul>, <li>, <b>, <i>.\n"
                            f"- For scores, use a styled badge: <span style='background: rgba(239, 68, 68, 0.15); border: 1px solid rgba(239, 68, 68, 0.3); color: #EF4444; padding: 0.15rem 0.5rem; border-radius: 4px; font-weight: bold;'>Score: X/10</span> if score is below 6, or green badge <span style='background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.3); color: #10B981; padding: 0.15rem 0.5rem; border-radius: 4px; font-weight: bold;'>Score: X/10</span> if 6 or above.\n"
                            f"- Conclude with a total score card wrapped in a styled container at the very end.\n\n"
                            f"Course Notes Context:\n{grading_context}\n\n"
                            f"Student Exam Submission:\n{grading_block}\n"
                            f"Detailed Grading Review:"
                        )
                        
                        try:
                            llm = Ollama(model="llama3.1", temperature=0.2)
                            grading_response = llm.invoke(prof_prompt)
                            st.session_state.quiz_feedback = grading_response
                            st.rerun()
                        except Exception as e:
                            st.error(f"Professor failed to grade your exam: {e}")
                            
            # Display grading report if available
            if st.session_state.quiz_feedback:
                st.markdown("---")
                st.markdown(f"""
                <div class="glass-card">
                    <h3 style="margin-top: 0; color: #A855F7; margin-bottom: 1.5rem;">🎓 Professor's Grading & Feedback Report</h3>
                    <div style="color: #F3F4F6; line-height: 1.6; font-size: 0.95rem;">
                        {st.session_state.quiz_feedback}
                    </div>
                </div>
                """, unsafe_allow_html=True)
        elif st.session_state.quiz_generated:
            st.warning("⚠️ Quiz generation failed to return parseable questions. Please try generating again.")

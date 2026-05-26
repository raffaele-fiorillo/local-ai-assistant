# 🎓 EduQuery AI — Local RAG Assistant

EduQuery AI is an intelligent educational assistant designed to operate **100% offline**. It allows students and professionals to upload their university notes or PDF documents, index them into a local vector database, and interact with them through a modern and engaging user interface.

The application leverages local language models via **Ollama** (Llama 3.1) and the power of **LangChain** and **ChromaDB** to ensure that none of your data ever leaves your machine.

---

## ✨ Key Features

*   **🔒 100% Offline & Private**: All computations, embeddings, and model responses run entirely locally. Your documents stay safe and private on your own PC.
*   **📂 Multi-File Indexing**: Upload and index **multiple PDF files at the same time**. The system splits the documents into chunks and stores them in the local vector store.
*   **💬 Chat Assistant with Citations**: Ask questions about your notes and receive detailed, academic answers. Each response includes an interactive panel with **reference sources** (original file name and the exact page number from which the context was retrieved).
*   **📝 Exam Quizzer (Self-Assessment Mode)**:
    *   The AI scans key concepts in your notes and generates **3 challenging, open-ended exam questions** to test your understanding.
    *   An integrated **AI Professor** grades your answers, assigning scores from 0 to 10 for each question, and delivers detailed feedback in a styled HTML scorecard with colored badges.
*   **💎 Premium Glassmorphism Design**: A custom dark-themed Streamlit user interface featuring CSS enhancements, hover micro-animations, curated color gradients, and a premium layout ideal for presentations and videos.
*   **💻 Fallback CLI Mode**: Includes a lightweight command-line interface chat client (`main.py`) to quickly interact with Llama 3.1.

---

## 🛠️ Tech Stack

*   **User Interface**: [Streamlit](https://streamlit.io/) + Custom CSS
*   **RAG Orchestration**: [LangChain](https://www.langchain.com/) (LangChain Community & Core)
*   **Vector Database**: [ChromaDB](https://www.trychroma.com/) (local database persisted in `./chroma_db`)
*   **Embeddings**: [HuggingFace](https://huggingface.co/) (`sentence-transformers/all-MiniLM-L6-v2` running locally)
*   **LLM Engine**: [Ollama](https://ollama.com/) (running `llama3.1`)
*   **PDF Extraction**: `PyPDF` / `PyPDFLoader`

---

## 🚀 Setup & Installation

### 1. Prerequisites
*   **Python**: Version 3.10 or higher.
*   **Ollama**: Installed and running on your system.
    *   Download Ollama from [ollama.com](https://ollama.com/).
    *   Start Ollama and download the Llama 3.1 model by running in your terminal:
        ```bash
        ollama pull llama3.1
        ```

### 2. Clone & Install Dependencies
Navigate to the project directory:

```bash
cd "AI chat assistant"
```

Install the required Python packages using `requirements.txt`:

```bash
pip install -r requirements.txt
```

---

## 🎮 Running the Application

### 🌐 Streamlit GUI (Recommended)
To start the interactive web application with the premium UI, run:

```bash
streamlit run app.py
```

The application will open automatically in your default browser at `http://localhost:8501`.

### 💻 Command-Line Interface (CLI)
If you prefer a quick chat session directly in the terminal without opening a browser:

```bash
python main.py
```
*Type `exit` to close the chat session.*

### 🧪 Running Unit Tests
The project includes basic unit tests to verify that embeddings and components load correctly:

```bash
python -m unittest test_app.py
```

---

## 📂 Project Structure

```plaintext
├── app.py              # Main Streamlit application (RAG + Premium UI + Quizzer)
├── main.py             # Lightweight CLI client for direct Ollama communication
├── test_app.py         # Unit tests validating embeddings and basic imports
├── requirements.txt    # Required Python packages
├── README.md           # Project documentation
└── chroma_db/          # Local directory where the vector database is persisted
```

---

## 💡 Tips for Recording Your Demo Video
If you are recording a showcase or walkthrough video for this project, here is a suggested flow:
1.  **Preparation**: Show Ollama active in your terminal (`ollama list`) and launch the Streamlit app using `streamlit run app.py`.
2.  **Upload & Index**: Drag and drop 2 or 3 PDF documents containing structured topics (e.g., lecture notes or textbook chapters) in the sidebar. Click "⚡ Index Notes" and show the success message.
3.  **Chat**: Ask a specific question about the uploaded topics. Highlight the response along with the reference source cards showing the exact page number.
4.  **Quiz**: Switch the sidebar mode to **📝 Exam Quizzer**, click "Generate AI Exam," and write answers to the questions. Submit the exam to showcase the grading system, the detailed HTML feedback, and the score badges.

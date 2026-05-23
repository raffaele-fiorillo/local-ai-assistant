# Local AI Assistant — Episode 1: Core

A lightweight local AI chat assistant built in Python using Ollama and `llama3.2`. No API keys, no costs, no data sent anywhere — everything runs on your machine.

> *Part of the [Building a Local AI Assistant from Scratch](https://youtube.com/@RaffaeleDev) series.*

---

## Prerequisites

- **Python 3.10+**
- **Ollama** — download from [ollama.com](https://ollama.com)
- **llama3.2 model** — pull it with:

```bash
ollama pull llama3.2
```

---

## Installation

1. **Clone the repository**

```bash
git clone https://github.com/raffaele-fiorillo/local-ai-assistant.git
cd local-ai-assistant
```

2. **Create a virtual environment**

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

---

## How to Run

Make sure Ollama is running, then:

```bash
python main.py
```

Type `exit` to quit, or press `Ctrl+C`.

---

## Example

```
Welcome to your local AI Assistant!
Type 'exit' to quit the session.

You: hello, who are you?
Assistant: I'm a local AI assistant powered by Llama 3.2, running entirely on your machine via Ollama.

You: what did I just ask you?
Assistant: You asked me who I am.

You: exit
Assistant: Goodbye! Have a great day!
```

---

## What's Next

| Episode | Feature | Status |
|---------|---------|--------|
| 1 — Core | Terminal chat with streaming responses | ✅ Live |
| 2 — Memory | Persistent memory across sessions | 🔜 Coming soon |
| 3 — Files | Read and chat with PDF and text files | 🔜 Coming soon |
| 4 — Voice | Voice input instead of typing | 🔜 Coming soon |
| 5 — Web Search | Real-time web search integration | 🔜 Coming soon |
| 6 — Interface | Minimal UI with Streamlit | 🔜 Coming soon |

---

## Connect

[![YouTube](https://img.shields.io/badge/YouTube-FF0000?style=flat&logo=youtube&logoColor=white)](https://youtube.com/@RaffaeleDev)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/raffaele-fiorillo)
[![Instagram](https://img.shields.io/badge/Instagram-E4405F?style=flat&logo=instagram&logoColor=white)](https://instagram.com/raffaeledev_)
# Math Chatbot

A small terminal chatbot that can do **plus**, **minus** and **multiply** with two whole numbers.

Ollama understands your sentence and Python calculates the answer.

## Setup

1. Install Ollama from https://ollama.com/download
2. Install Python from https://www.python.org/downloads/
3. Run:

```bash
ollama pull llama3.2
python -m pip install -r requirements.txt
```

## Run

```bash
python chatbot.py
```

Then try `what is five plus three?`, and type `exit` to quit.

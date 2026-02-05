JARVIS

A local AI chatbot with built-in memory that remembers things you tell it about yourself.


FEATURES

- Runs locally using Ollama (no API keys needed)
- Remembers personal info you share (name, preferences, etc.)
- Casual and friendly personality
- Memory saved to JSON file between sessions
- Simple terminal interface


REQUIREMENTS

- Python 3
- Ollama installed and running
- llama3:8b-instruct-q2_K model (or change MODEL in script)


QUICK START

1. Install Ollama from https://ollama.ai

2. Pull the model:
   ollama pull llama3:8b-instruct-q2_K

3. Run Jarvis:
   python chatbot.py


COMMANDS

/quit   - Exit the chatbot
/clear  - Clear all saved memory
/memory - Show what Jarvis remembers about you


HOW MEMORY WORKS

Jarvis automatically saves things you say containing keywords like:
- "my name is..."
- "I like..." or "I love..."
- "I work at..." or "my job is..."
- "remember that..."

Memory is stored in jarvis_memory.json and loads automatically next session.

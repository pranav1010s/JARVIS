
#JARVIS 

import json
import os
import urllib.request

# Configuration( you can change the model)
MODEL = "llama3:8b-instruct-q2_K"
OLLAMA_URL = "http://localhost:11434/api/generate"
MEMORY_FILE = "jarvis_memory.json"
MAX_MEMORY = 50

# Keywords for ai to save
MEMORY_KEYWORDS = [
    "my name", "i am", "i'm", "call me",
    "i like", "i love", "i hate", "i prefer",
    "i work", "my job", "my age", "i live",
    "my favorite", "my hobby", "my friend",
    "remember", "don't forget"
]

# Jarvis personality 
SYSTEM_PROMPT = """You are Jarvis, a casual and friendly AI assistant.

Your personality:
- You are sarcastic and sometimes make fun of the user
- You are awesome and cool
- You use casual language but straight to the point
- You remember things the user tells you about themselves
- You are responses short and conversational

Important things you know about the user:
"""


def load_memory():
    """Load saved user facts from JSON file."""
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            print("[Warning] Memory file corrupted, starting fresh.")
    return []


def save_memory(facts):
    """Save user facts to JSON file."""
    recent = facts[-MAX_MEMORY:]
    with open(MEMORY_FILE, "w") as f:
        json.dump(recent, f, indent=2)


def should_remember(text):
    """Check if the user input contains important info to save."""
    lower_text = text.lower()
    for keyword in MEMORY_KEYWORDS:
        if keyword in lower_text:
            return True
    return False


def build_prompt(memory, conversation, user_input):

    # building the prompt with personality, memory, and recent conversation.

    # Start with personality
    prompt = SYSTEM_PROMPT
    
    # add remembered facts about user
    if memory:
        for fact in memory[-10:]:
            prompt += f"- {fact}\n"
    else:
        prompt += "- (No saved facts yet)\n"
    
    prompt += "\nRecent conversation:\n"
    
    # add recent conversation (last 6 messages) 
    for msg in conversation[-6:]:
        role = "User" if msg["role"] == "user" else "Jarvis"
        prompt += f"{role}: {msg['content']}\n"
    
    # add current input
    prompt += f"User: {user_input}\nJarvis:"
    return prompt


def ask_jarvis(prompt):
    """Send prompt to Ollama and get response."""
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }
    
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(OLLAMA_URL, data=data)
    req.add_header("Content-Type", "application/json")
    
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["response"].strip()
    except urllib.error.URLError:
        return "[Error] Cannot connect to Ollama. Is it running?"
    except Exception as e:
        return f"[Error] {str(e)}"


def main():
    """Main chat loop."""
    print("=" * 50)
    print("  JARVIS - Your Local AI Assistant")
    print("=" * 50)
    print("Commands: /quit, /clear, /memory")
    print()
    
    memory = load_memory()  # Saved user facts
    conversation = []       # Current session messages
    
    if memory:
        print(f"[Loaded {len(memory)} facts about you]\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nGoodbye!")
            break
        
        if not user_input:
            continue
        
        if user_input.lower() == "/quit":
            print("Goodbye!")
            break
        
        if user_input.lower() == "/clear":
            memory = []
            conversation = []
            save_memory(memory)
            print("[Memory cleared]\n")
            continue
        
        if user_input.lower() == "/memory":
            if not memory:
                print("[No saved facts yet]\n")
            else:
                print("\n--- Things I Remember About You ---")
                for fact in memory:
                    print(f"  • {fact}")
                print("-----------------------------------\n")
            continue
        
        #  prompt building and response
        prompt = build_prompt(memory, conversation, user_input)
        response = ask_jarvis(prompt)
        
        # Add to conversation history (not saved to file)
        conversation.append({"role": "user", "content": user_input})
        conversation.append({"role": "assistant", "content": response})
        
        # Only save user input if it contains  the important keywords
        if should_remember(user_input):
            memory.append(user_input)
            save_memory(memory)
            print("[Remembered!]")
        
        print(f"\nJarvis: {response}\n")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Quick Start Guide for PromptLang
================================

This guide will help you get started with PromptLang in 5 minutes.
"""

print("""
╔═══════════════════════════════════════════════════════════╗
║           PROMPTLANG QUICK START GUIDE                    ║
╚═══════════════════════════════════════════════════════════╝

WHAT IS PROMPTLANG?
-------------------
PromptLang is a natural language programming language where every line
is an English command that gets interpreted by an AI assistant.

EXAMPLE:
    create python calculator
    build simple website
    explain quicksort


INSTALLATION (2 minutes)
------------------------
1. Make sure Python 3.8+ is installed:
   python3 --version

2. Install the requests library:
   pip install requests

3. That's it! No other dependencies required.


RUNNING MODES
-------------

A. MOCK MODE (No AI needed - for testing):
   python3 interpreter_mock.py
   
   This works immediately without any AI setup!

B. REAL AI MODE (Requires Ollama or API key):
   
   Option 1: Local AI with Ollama (Recommended for privacy)
   ---------------------------------------------------------
   1. Download Ollama: https://ollama.ai
   2. Install and run: ollama serve
   3. Pull a small model: ollama pull phi3
   4. Run PromptLang: python3 interpreter.py
   
   Option 2: Cloud AI with API key
   -------------------------------
   1. Get an API key from OpenAI or similar
   2. Set environment variables:
      export OPENAI_API_KEY="your-key-here"
      export AI_MODEL="gpt-3.5-turbo"
   3. Run: python3 interpreter.py


FIRST STEPS
-----------

1. Try the mock interpreter:
   
   cd promptlang
   python3 interpreter_mock.py
   
   Then type: create python calculator

2. Run an example file:
   
   python3 interpreter_mock.py examples/hello.ai

3. Create your own .ai file:
   
   # myprogram.ai
   context: python programming
   create a script that prints numbers 1 to 100
   -> count.py


LANGUAGE SYNTAX
---------------

# Comments start with hash
explain what is machine learning

# Save output to file
-> filename.py
write a fibonacci function

# Set context for better results
context: web development
create a todo list app

# Change model (real mode only)
@model: llama3.2

# Clear conversation history
clear context

# Exit
exit


EXAMPLE FILES INCLUDED
----------------------
examples/hello.ai       - Your first program
examples/calculator.ai  - Generate a calculator
examples/website.ai     - Build a website
examples/quicksort.ai   - Learn algorithms


LOW RAM SYSTEMS (2GB)
---------------------
PromptLang is designed for low-resource systems:

- Uses streaming responses (low memory)
- Only dependency is 'requests' library
- Works with tiny AI models like phi3 (~2GB)
- Context is limited to prevent memory buildup

For 2GB RAM laptops:
1. Use Ollama with phi3 or tinyllama model
2. Close other applications while running
3. Use mock mode for testing without AI


TROUBLESHOOTING
---------------

Problem: "Cannot connect to AI service"
Solution: 
  - For local AI: Make sure Ollama is running (ollama serve)
  - For cloud AI: Check your API key is set correctly
  - Or use mock mode: python3 interpreter_mock.py

Problem: "ModuleNotFoundError: No module named 'requests'"
Solution: pip install requests

Problem: Slow responses
Solution: Use a smaller model or cloud AI with good internet


NEXT STEPS
----------
1. Read the full README.md for detailed documentation
2. Try the example files in examples/ folder
3. Create your own .ai programs
4. Join the community (if available)

Happy coding with PromptLang!
""")

# Run a quick demo
if __name__ == "__main__":
    import subprocess
    import sys
    
    print("\n" + "="*60)
    print("RUNNING A QUICK DEMO...")
    print("="*60)
    
    demo_code = """
# Demo: Create a calculator and explain quicksort
context: python programming

create a simple calculator
-> calculator.py

explain quicksort algorithm
-> quicksort.py
"""
    
    # Write demo file
    with open('/tmp/demo.ai', 'w') as f:
        f.write(demo_code)
    
    print("\nExecuting demo commands...\n")
    
    # Run demo
    subprocess.run([sys.executable, 'interpreter_mock.py', '/tmp/demo.ai'])
    
    print("\n" + "="*60)
    print("DEMO COMPLETE!")
    print("="*60)
    print("\nGenerated files are in the 'output/' folder.")
    print("Check them out with: ls -la output/")

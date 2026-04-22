# PromptLang - A Natural Language Programming Language

## Language Name
**PromptLang** (`.ai` files)

## Philosophy
Every line in PromptLang is a natural language instruction that gets interpreted by an AI model. The language is designed to be simple, intuitive, and accessible to beginners.

## Syntax Design

### Basic Syntax
```
# Comments start with #
create python calculator
build simple website
explain quicksort
```

### Special Commands (Built-in)
```
# Save output to file
-> filename.py

# Set AI model parameters
@model: local
@temperature: 0.7

# Include another file
include other.ai

# Set context for subsequent commands
context: python development
```

### Example .ai File
```ai
# calculator.ai
# A simple calculator generator

context: python programming

create a simple calculator with add, subtract, multiply, divide
-> calculator.py

explain how the calculator works

create unit tests for the calculator
-> test_calculator.py
```

## Folder Structure
```
promptlang/
├── interpreter.py      # Main interpreter code
├── ai_engine.py        # AI model connection layer
├── models/             # Local AI models storage
├── examples/           # Example .ai files
│   ├── hello.ai
│   ├── calculator.ai
│   └── website.ai
├── output/             # Generated files saved here
└── README.md           # This file
```

## Features

1. **Natural Language First**: Every line is plain English (or any language)
2. **File-based or Interactive**: Run from `.ai` files or terminal REPL
3. **Local AI Support**: Works with lightweight local models (2GB RAM friendly)
4. **Code Generation**: Automatically save generated code to files
5. **Context Awareness**: Maintain context across multiple commands
6. **Simple Syntax**: No complex grammar, just natural language

## Installation & Running

### Prerequisites
- Python 3.8+
- Optional: Ollama for local AI (lightweight, runs on 2GB RAM)

### Install Dependencies
```bash
pip install requests
# Optional: For local AI
# Follow https://ollama.ai for installation
```

### Run Modes

#### 1. Interactive Mode (REPL)
```bash
python interpreter.py
```

#### 2. File Mode
```bash
python interpreter.py examples/hello.ai
```

#### 3. With Local AI (Ollama)
```bash
# Start Ollama with a small model
ollama run phi3  # or llama3.2, mistral, etc.

# Then run PromptLang
python interpreter.py examples/calculator.ai
```

#### 4. With API Key (OpenAI-compatible)
```bash
export OPENAI_API_KEY="your-key"
export AI_MODEL="gpt-3.5-turbo"
python interpreter.py examples/hello.ai
```

## Example Commands and Outputs

### Example 1: Hello World
**File**: `examples/hello.ai`
```ai
# Simple greeting
write a hello world program in python
-> hello.py
```

**Output**:
```
[PromptLang] Processing: write a hello world program in python
[AI Response] 
print("Hello, World!")

[Saved] -> output/hello.py
```

### Example 2: Calculator
**File**: `examples/calculator.ai`
```ai
context: python programming

create a calculator with basic operations
-> calculator.py

add error handling for division by zero
update calculator.py
```

**Output**:
```
[PromptLang] Context set: python programming
[PromptLang] Processing: create a calculator with basic operations
[AI Response]
def add(a, b): return a + b
def subtract(a, b): return a - b
def multiply(a, b): return a * b
def divide(a, b): 
    if b == 0: raise ValueError("Cannot divide by zero")
    return a / b

[Saved] -> output/calculator.py
[PromptLang] Processing: add error handling for division by zero
...
```

### Example 3: Interactive Session
```bash
$ python interpreter.py
>>> explain quicksort
Quicksort is a divide-and-conquer algorithm...

>>> create python implementation
def quicksort(arr):
    if len(arr) <= 1: return arr
    ...

>>> exit
Goodbye!
```

## Low-RAM Optimization

For 2GB RAM laptops:
1. Use **Ollama** with tiny models (phi-3, tinyllama)
2. Set `@model: local` to use local inference
3. Process one command at a time (streaming)
4. No heavy dependencies (only `requests` library)

## Architecture

```
User Input (.ai file or terminal)
        ↓
   Interpreter (interpreter.py)
        ↓
   Parse & Process Commands
        ↓
   AI Engine (ai_engine.py)
        ↓
   Local AI (Ollama) or Cloud API
        ↓
   Display/Save Results
```

## Getting Started Quick Guide

1. **Create your first .ai file**:
```ai
# my_first_program.ai
create a python script that prints numbers 1 to 10
-> count.py

explain what the script does
```

2. **Run it**:
```bash
python interpreter.py my_first_program.ai
```

3. **Check output**:
```bash
cat output/count.py
```

That's it! You're now programming in PromptLang!

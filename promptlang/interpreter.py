#!/usr/bin/env python3
"""
PromptLang Interpreter
The main interpreter for the PromptLang natural language programming language.

Usage:
    python interpreter.py              # Interactive mode (REPL)
    python interpreter.py script.ai    # Run from file
    echo "command" | python interpreter.py  # Pipe input

Features:
    - Natural language commands
    - File output with -> syntax
    - Context management
    - Low RAM usage (2GB compatible)
"""

import os
import sys
import re
import argparse
from pathlib import Path

# Import AI engine
from ai_engine import create_engine, AIEngine


class PromptLangInterpreter:
    """
    Main interpreter class for PromptLang.
    Processes natural language commands and sends them to the AI.
    """
    
    def __init__(self, ai_engine: AIEngine = None, output_dir: str = "output"):
        """
        Initialize the interpreter.
        
        Args:
            ai_engine: AI engine instance (created automatically if None)
            output_dir: Directory to save generated files
        """
        self.ai_engine = ai_engine or create_engine()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Current context for multi-line sessions
        self.current_context = None
        
        # Pending file output (set by -> command)
        self.pending_output_file = None
        
        # Statistics
        self.commands_processed = 0
        self.files_generated = 0
    
    def parse_line(self, line: str) -> dict:
        """
        Parse a single line of PromptLang code.
        
        Args:
            line: A line of PromptLang code
            
        Returns:
            Dictionary with parsed command type and data
        """
        line = line.strip()
        
        # Empty line or comment
        if not line or line.startswith('#'):
            return {'type': 'ignore', 'content': line}
        
        # File output directive: -> filename.ext
        if line.startswith('->'):
            filename = line[2:].strip()
            return {'type': 'output_file', 'filename': filename}
        
        # Model setting: @model: name
        if line.startswith('@model:'):
            model = line.split(':', 1)[1].strip()
            return {'type': 'set_model', 'model': model}
        
        # Temperature setting: @temperature: 0.7
        if line.startswith('@temperature:'):
            try:
                temp = float(line.split(':', 1)[1].strip())
                return {'type': 'set_temperature', 'temperature': temp}
            except ValueError:
                return {'type': 'error', 'message': 'Invalid temperature value'}
        
        # Include directive: include filename.ai
        if line.lower().startswith('include '):
            filename = line[8:].strip()
            return {'type': 'include', 'filename': filename}
        
        # Context setting: context: description
        if line.lower().startswith('context:'):
            context = line.split(':', 1)[1].strip()
            return {'type': 'set_context', 'context': context}
        
        # Clear context command
        if line.lower() == 'clear context':
            return {'type': 'clear_context'}
        
        # Exit commands
        if line.lower() in ['exit', 'quit', 'bye']:
            return {'type': 'exit'}
        
        # Help command
        if line.lower() in ['help', '?']:
            return {'type': 'help'}
        
        # Regular prompt (natural language command)
        return {'type': 'prompt', 'content': line}
    
    def process_command(self, parsed: dict) -> bool:
        """
        Process a parsed command.
        
        Args:
            parsed: Parsed command dictionary
            
        Returns:
            True to continue, False to exit
        """
        cmd_type = parsed['type']
        
        # Ignore comments and empty lines
        if cmd_type == 'ignore':
            return True
        
        # Set output file for next response
        if cmd_type == 'output_file':
            self.pending_output_file = parsed['filename']
            print(f"[PromptLang] Next output will be saved to: {self.output_dir / parsed['filename']}")
            return True
        
        # Change AI model
        if cmd_type == 'set_model':
            model = parsed['model']
            print(f"[PromptLang] Switching to model: {model}")
            self.ai_engine = create_engine(model=model)
            return True
        
        # Set temperature (not implemented in simple version)
        if cmd_type == 'set_temperature':
            print(f"[PromptLang] Temperature setting noted: {parsed['temperature']}")
            return True
        
        # Include another file
        if cmd_type == 'include':
            filename = parsed['filename']
            print(f"[PromptLang] Including: {filename}")
            self.run_file(filename)
            return True
        
        # Set context
        if cmd_type == 'set_context':
            self.current_context = parsed['context']
            print(f"[PromptLang] Context set: {self.current_context}")
            return True
        
        # Clear context
        if cmd_type == 'clear_context':
            self.ai_engine.clear_context()
            self.current_context = None
            print("[PromptLang] Context cleared")
            return True
        
        # Show help
        if cmd_type == 'help':
            self.show_help()
            return True
        
        # Exit
        if cmd_type == 'exit':
            print("Goodbye!")
            return False
        
        # Error
        if cmd_type == 'error':
            print(f"[Error] {parsed['message']}")
            return True
        
        # Regular prompt - send to AI
        if cmd_type == 'prompt':
            return self.handle_prompt(parsed['content'])
        
        return True
    
    def handle_prompt(self, prompt: str) -> bool:
        """
        Send a prompt to the AI and handle the response.
        
        Args:
            prompt: The natural language prompt
            
        Returns:
            True to continue
        """
        self.commands_processed += 1
        
        print(f"\n[PromptLang] Processing: {prompt}")
        print("[AI Response]", end=" ", flush=True)
        
        # Collect full response for potential file saving
        full_response = ""
        
        try:
            # Stream the response
            for chunk in self.ai_engine.query(prompt, self.current_context):
                print(chunk, end="", flush=True)
                full_response += chunk
            
            print()  # Newline after response
            
            # Save to file if pending output
            if self.pending_output_file and full_response.strip():
                filepath = self.output_dir / self.pending_output_file
                self.save_to_file(filepath, full_response)
                self.pending_output_file = None
            
        except KeyboardInterrupt:
            print("\n[Interrupted]")
            self.pending_output_file = None
        
        return True
    
    def save_to_file(self, filepath: Path, content: str):
        """Save content to a file."""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        self.files_generated += 1
        print(f"[Saved] -> {filepath}")
    
    def run_line(self, line: str) -> bool:
        """
        Process a single line.
        
        Args:
            line: Line of PromptLang code
            
        Returns:
            True to continue, False to exit
        """
        parsed = self.parse_line(line)
        return self.process_command(parsed)
    
    def run_file(self, filepath: str):
        """
        Run a PromptLang file.
        
        Args:
            filepath: Path to the .ai file
        """
        path = Path(filepath)
        
        if not path.exists():
            # Try relative to current directory
            path = Path(__file__).parent / filepath
            if not path.exists():
                print(f"[Error] File not found: {filepath}")
                return
        
        print(f"[PromptLang] Running: {path}")
        print("-" * 50)
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        print(f"Line {line_num}: {line[:50]}{'...' if len(line) > 50 else ''}")
                    
                    should_continue = self.run_line(line)
                    if not should_continue:
                        break
            
            print("-" * 50)
            print(f"[PromptLang] Finished. Commands: {self.commands_processed}, Files: {self.files_generated}")
            
        except Exception as e:
            print(f"[Error] Failed to read file: {e}")
    
    def run_repl(self):
        """Run interactive REPL mode."""
        print("=" * 60)
        print("PromptLang Interactive Mode")
        print("=" * 60)
        print(f"AI Engine: {self.ai_engine.mode} ({self.ai_engine.model})")
        print(f"Output directory: {self.output_dir}")
        print()
        print("Commands:")
        print("  -> filename    : Save next response to file")
        print("  context: text  : Set conversation context")
        print("  clear context  : Clear conversation history")
        print("  help           : Show this help")
        print("  exit/quit      : Exit the interpreter")
        print()
        print("Type your natural language commands below:")
        print("=" * 60)
        
        while True:
            try:
                # Show prompt
                prefix = ">>> "
                if self.pending_output_file:
                    prefix = f">>> (saving to {self.pending_output_file}) "
                
                user_input = input(prefix).strip()
                
                if not user_input:
                    continue
                
                should_continue = self.run_line(user_input)
                if not should_continue:
                    break
                    
            except KeyboardInterrupt:
                print("\nUse 'exit' to quit")
            except EOFError:
                print("\nGoodbye!")
                break
    
    def show_help(self):
        """Display help information."""
        help_text = """
PromptLang Help
===============

SYNTAX:
  # Comment               : Lines starting with # are ignored
  natural language        : Any natural language prompt
  -> filename             : Save next AI response to file
  context: description    : Set conversation context
  @model: name            : Change AI model
  include file.ai         : Include another PromptLang file
  clear context           : Clear conversation history
  exit/quit               : Exit the interpreter

EXAMPLES:
  create python calculator
  -> calculator.py
  
  explain quicksort
  
  context: web development
  build a todo list website
  -> index.html

MODES:
  - Local AI: Install Ollama (https://ollama.ai)
              Run: ollama pull phi3
              Then use PromptLang normally
  
  - Cloud AI: Set environment variables:
              export OPENAI_API_KEY="your-key"
              export AI_MODEL="gpt-3.5-turbo"
"""
        print(help_text)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='PromptLang - Natural Language Programming',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python interpreter.py                  # Interactive mode
  python interpreter.py script.ai        # Run file
  echo "hello" | python interpreter.py   # Pipe input
        """
    )
    
    parser.add_argument(
        'file',
        nargs='?',
        help='.ai file to execute'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory for generated files (default: output)'
    )
    
    parser.add_argument(
        '-m', '--model',
        help='AI model to use (default: from env or phi3)'
    )
    
    parser.add_argument(
        '--api-base',
        help='API base URL (default: http://localhost:11434 for local)'
    )
    
    parser.add_argument(
        '--no-check',
        action='store_true',
        help='Skip AI availability check'
    )
    
    args = parser.parse_args()
    
    # Create AI engine
    ai_engine = create_engine(
        model=args.model,
        api_base=args.api_base
    )
    
    # Check AI availability (unless skipped)
    if not args.no_check:
        print("[PromptLang] Checking AI service...", end=" ")
        if ai_engine.is_available():
            print(f"OK ({ai_engine.mode}: {ai_engine.model})")
        else:
            print("NOT AVAILABLE")
            print("\n[Warning] AI service is not available.")
            if ai_engine.mode == 'local':
                print("\nTo use local AI:")
                print("  1. Install Ollama: https://ollama.ai")
                print("  2. Pull a model: ollama pull phi3")
                print("  3. Start Ollama: ollama serve")
            else:
                print("\nTo use cloud AI:")
                print("  Set OPENAI_API_KEY environment variable")
            print("\nContinuing anyway (responses will show errors)...\n")
    
    # Create interpreter
    interpreter = PromptLangInterpreter(
        ai_engine=ai_engine,
        output_dir=args.output
    )
    
    # Run based on input method
    if args.file:
        # File mode
        interpreter.run_file(args.file)
    elif not sys.stdin.isatty():
        # Piped input mode
        print("[PromptLang] Reading from stdin...")
        for line in sys.stdin:
            should_continue = interpreter.run_line(line)
            if not should_continue:
                break
    else:
        # Interactive REPL mode
        interpreter.run_repl()


if __name__ == "__main__":
    main()

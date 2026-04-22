#!/usr/bin/env python3
"""
PromptLang Interpreter with Mock AI
Run this version to test PromptLang without needing Ollama or API keys.
"""

import os
import sys
import argparse
from pathlib import Path

# Import mock AI engine
from mock_ai import create_mock_engine, MockAIEngine


class PromptLangInterpreter:
    """
    Main interpreter class for PromptLang (Mock Version).
    """
    
    def __init__(self, ai_engine=None, output_dir="output"):
        self.ai_engine = ai_engine or create_mock_engine()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.current_context = None
        self.pending_output_file = None
        self.commands_processed = 0
        self.files_generated = 0
    
    def parse_line(self, line):
        line = line.strip()
        
        if not line or line.startswith('#'):
            return {'type': 'ignore', 'content': line}
        
        if line.startswith('->'):
            filename = line[2:].strip()
            return {'type': 'output_file', 'filename': filename}
        
        if line.startswith('@model:'):
            model = line.split(':', 1)[1].strip()
            return {'type': 'set_model', 'model': model}
        
        if line.startswith('@temperature:'):
            try:
                temp = float(line.split(':', 1)[1].strip())
                return {'type': 'set_temperature', 'temperature': temp}
            except ValueError:
                return {'type': 'error', 'message': 'Invalid temperature value'}
        
        if line.lower().startswith('include '):
            filename = line[8:].strip()
            return {'type': 'include', 'filename': filename}
        
        if line.lower().startswith('context:'):
            context = line.split(':', 1)[1].strip()
            return {'type': 'set_context', 'context': context}
        
        if line.lower() == 'clear context':
            return {'type': 'clear_context'}
        
        if line.lower() in ['exit', 'quit', 'bye']:
            return {'type': 'exit'}
        
        if line.lower() in ['help', '?']:
            return {'type': 'help'}
        
        return {'type': 'prompt', 'content': line}
    
    def process_command(self, parsed):
        cmd_type = parsed['type']
        
        if cmd_type == 'ignore':
            return True
        
        if cmd_type == 'output_file':
            self.pending_output_file = parsed['filename']
            print(f"[PromptLang] Next output will be saved to: {self.output_dir / parsed['filename']}")
            return True
        
        if cmd_type == 'set_model':
            print(f"[PromptLang] Model setting noted: {parsed['model']}")
            return True
        
        if cmd_type == 'set_temperature':
            print(f"[PromptLang] Temperature setting noted: {parsed['temperature']}")
            return True
        
        if cmd_type == 'include':
            filename = parsed['filename']
            print(f"[PromptLang] Including: {filename}")
            self.run_file(filename)
            return True
        
        if cmd_type == 'set_context':
            self.current_context = parsed['context']
            print(f"[PromptLang] Context set: {self.current_context}")
            return True
        
        if cmd_type == 'clear_context':
            self.ai_engine.clear_context()
            self.current_context = None
            print("[PromptLang] Context cleared")
            return True
        
        if cmd_type == 'help':
            self.show_help()
            return True
        
        if cmd_type == 'exit':
            print("Goodbye!")
            return False
        
        if cmd_type == 'error':
            print(f"[Error] {parsed['message']}")
            return True
        
        if cmd_type == 'prompt':
            return self.handle_prompt(parsed['content'])
        
        return True
    
    def handle_prompt(self, prompt):
        self.commands_processed += 1
        
        print(f"\n[PromptLang] Processing: {prompt}")
        print("[AI Response]", end=" ", flush=True)
        
        full_response = ""
        
        try:
            for chunk in self.ai_engine.query(prompt, self.current_context):
                print(chunk, end="", flush=True)
                full_response += chunk
            
            print()
            
            if self.pending_output_file and full_response.strip():
                filepath = self.output_dir / self.pending_output_file
                self.save_to_file(filepath, full_response)
                self.pending_output_file = None
            
        except KeyboardInterrupt:
            print("\n[Interrupted]")
            self.pending_output_file = None
        
        return True
    
    def save_to_file(self, filepath, content):
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        self.files_generated += 1
        print(f"[Saved] -> {filepath}")
    
    def run_line(self, line):
        parsed = self.parse_line(line)
        return self.process_command(parsed)
    
    def run_file(self, filepath):
        path = Path(filepath)
        
        if not path.exists():
            path = Path(__file__).parent / filepath
            if not path.exists():
                print(f"[Error] File not found: {filepath}")
                return
        
        print(f"[PromptLang] Running: {path}")
        print("-" * 50)
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line_stripped = line.strip()
                    if line_stripped and not line_stripped.startswith('#'):
                        preview = line_stripped[:50] + ('...' if len(line_stripped) > 50 else '')
                        print(f"Line {line_num}: {preview}")
                    
                    should_continue = self.run_line(line)
                    if not should_continue:
                        break
            
            print("-" * 50)
            print(f"[PromptLang] Finished. Commands: {self.commands_processed}, Files: {self.files_generated}")
            
        except Exception as e:
            print(f"[Error] Failed to read file: {e}")
    
    def run_repl(self):
        print("=" * 60)
        print("PromptLang Interactive Mode (MOCK)")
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
        help_text = """
PromptLang Help (Mock Version)
==============================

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

NOTE: This is the MOCK version for testing without real AI.
      Use interpreter.py for real AI connections.
"""
        print(help_text)


def main():
    parser = argparse.ArgumentParser(
        description='PromptLang - Natural Language Programming (Mock Version)'
    )
    
    parser.add_argument('file', nargs='?', help='.ai file to execute')
    parser.add_argument('-o', '--output', default='output', help='Output directory')
    
    args = parser.parse_args()
    
    ai_engine = create_mock_engine()
    interpreter = PromptLangInterpreter(ai_engine=ai_engine, output_dir=args.output)
    
    if args.file:
        interpreter.run_file(args.file)
    elif not sys.stdin.isatty():
        print("[PromptLang] Reading from stdin...")
        for line in sys.stdin:
            should_continue = interpreter.run_line(line)
            if not should_continue:
                break
    else:
        interpreter.run_repl()


if __name__ == "__main__":
    main()

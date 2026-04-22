#!/usr/bin/env python3
"""
Mock AI Engine for Testing PromptLang without a real AI service.
Useful for testing the interpreter on systems without Ollama or API keys.
"""

import random


class MockAIEngine:
    """
    Mock AI engine that returns predefined responses for testing.
    """
    
    def __init__(self):
        self.model = "mock"
        self.mode = "mock"
        self.context_messages = []
        
        # Predefined responses for common prompts
        self.responses = {
            "hello": "Hello! I'm your AI assistant. How can I help you today?",
            "hi": "Hi there! What would you like to create?",
            "calculator": '''class Calculator:
    """A simple calculator class."""
    
    def add(self, a, b):
        return a + b
    
    def subtract(self, a, b):
        return a - b
    
    def multiply(self, a, b):
        return a * b
    
    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b''',
            
            "quick sort": '''def quicksort(arr):
    """Sort an array using the quicksort algorithm."""
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    return quicksort(left) + middle + quicksort(right)

# Example usage:
arr = [3, 6, 8, 10, 1, 2, 1]
print(quicksort(arr))  # Output: [1, 1, 2, 3, 6, 8, 10]''',
            
            "website": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Portfolio</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>Welcome to My Portfolio</h1>
    </header>
    <main>
        <section id="about">
            <h2>About Me</h2>
            <p>Hello! I'm a developer.</p>
        </section>
    </main>
</body>
</html>''',
            
            "default": "This is a mock response. In a real system, this would come from an AI model. Your prompt was understood and processed."
        }
    
    def query(self, prompt, context=None):
        """Stream a mock response."""
        prompt_lower = prompt.lower()
        
        # Priority matching for better results (order matters!)
        if "calculator" in prompt_lower or "calc" in prompt_lower:
            response = self.responses["calculator"]
        elif "quick" in prompt_lower or "sort" in prompt_lower:
            response = self.responses["quick sort"]
        elif "website" in prompt_lower or "html" in prompt_lower:
            response = self.responses["website"]
        elif "world" in prompt_lower or "print" in prompt_lower or "python program" in prompt_lower:
            response = '''print("Hello, World!")

# This is a simple Python program
# Run it with: python3 hello.py'''
        elif "hello" in prompt_lower or "hi" in prompt_lower or "introduce" in prompt_lower:
            response = self.responses["hello"]
        else:
            response = self.responses["default"]
        
        # Stream character by character (simulated)
        for char in response:
            yield char
    
    def query_sync(self, prompt, context=None):
        """Get complete mock response."""
        return ''.join(self.query(prompt, context))
    
    def is_available(self):
        return True
    
    def list_models(self):
        return ["mock-model"]
    
    def clear_context(self):
        self.context_messages = []


def create_mock_engine():
    """Factory function to create a mock AI engine."""
    return MockAIEngine()


if __name__ == "__main__":
    print("Testing Mock AI Engine...")
    engine = create_mock_engine()
    
    print(f"\nTest 1: Hello")
    response = engine.query_sync("say hello")
    print(f"Response: {response}")
    
    print(f"\nTest 2: Calculator")
    response = engine.query_sync("create a calculator")
    print(f"Response:\n{response}")
    
    print(f"\nTest 3: Quicksort")
    response = engine.query_sync("explain quicksort")
    print(f"Response:\n{response}")

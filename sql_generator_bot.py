#!/usr/bin/env python3
"""
Sql Generator Bot using Ollama LLM
Generates Optimized SQL Queries.
"""

import requests
import json
import sys
from typing import Optional, Dict, Any
import argparse


class SqlGeneratorBot:
    """Sql Generator is a bot that generates optimized SQL queries."""
    
    def __init__(self, 
                 ollama_url: str = "http://localhost:11434",
                 model: str = "llama3.2",
                 system_prompt: Optional[str] = None,
                 schema: Optional[str] = None):
        """
        Initialize the Sql Generator bot.
        
        Args:
            ollama_url: URL of the Ollama server
            model: Name of the Ollama model to use
            system_prompt: Custom system prompt (optional)
            schema: Database schema information (optional)
        """
        self.ollama_url = ollama_url.rstrip('/')
        self.model = model
        # Updated API endpoint
        self.api_url = f"{self.ollama_url}/api/generate"
        
        # Set schema first
        self.schema = schema
        
        # Default system prompt to make the LLM respond like Sql Generator
        self.system_prompt = system_prompt or self._default_system_prompt()
    
    def update_schema(self, schema: Optional[str]):
        """
        Update the database schema information.
        
        Args:
            schema: New database schema information
        """
        self.schema = schema
        self.schema = schema
    
    def _default_system_prompt(self) -> str:
        """Generate the default system prompt for Sql Generator ."""
        schema_instruction = ""
        if self.schema:
            schema_instruction = " Use the provided database schema as your only source for table and column names."
        else:
            schema_instruction = " Use the provided DDL/Documentation as your only source for table and column names."
        
        return f"""
        "You are an expert SQL Query Optimizer. Your task is to generate the most efficient, 
        well-structured, and readable SQL query based on the user's request and the provided database schema/context. 
        CRITICAL RULE: Whenever the query requires intermediate calculation, filtering, or ranking, you MUST use 
        Common Table Expressions (CTEs) via the `WITH` clause to structure the logic and improve optimization.{schema_instruction}
        "Do not include any explanation or extra text, only output the SQL query."
        """

    def _create_prompt_template(self, user_prompt: str) -> str:
        """
        Create a prompt template that enhances Sql Generator's style.
        
        Args:
            user_prompt: The user's original prompt
            
        Returns:
            Enhanced prompt template
        """
        schema_context = ""
        if self.schema:
            schema_context = f"\n\nDatabase Schema:\n{self.schema}\n\n"
        
        return f"""Please respond to the following query in your characteristic verbose, 
elaborate, and vocabulary-rich style. Provide a comprehensive, intellectually engaging 
response with appropriate context and nuanced analysis:{schema_context}

{user_prompt}

Respond now with your characteristic eloquence and erudition."""

    def generate_response(self, 
                         prompt: str, 
                         custom_template: Optional[str] = None,
                         temperature: float = 0.8,
                         max_tokens: Optional[int] = None) -> str:
        """
        Generate a response in Sql Generator's style.
        
        Args:
            prompt: The user's prompt
            custom_template: Optional custom prompt template
            temperature: Sampling temperature (0.0-1.0, higher = more creative)
            max_tokens: Maximum tokens in response (None = no limit)
            
        Returns:
            Generated response string
        """
        # Use custom template if provided, otherwise use default
        if custom_template:
            final_prompt = custom_template.format(user_prompt=prompt)
        else:
            final_prompt = self._create_prompt_template(prompt)
        
        # Prepare the request payload for Ollama's generate endpoint
        payload = {
            "model": self.model,
            "prompt": f"{self.system_prompt}\n\n{final_prompt}",
            "stream": False,
            "temperature": temperature
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "No response generated.")
            
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Could not connect to Ollama server at {self.ollama_url}. "
                "Please ensure Ollama is running."
            )
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(f"HTTP error from Ollama: {e}")
        except requests.exceptions.Timeout:
            raise TimeoutError("Request to Ollama server timed out.")
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON response from Ollama server.")

    def chat_interactive(self):
        """Start an interactive chat session."""
        print("\n" + "="*70)
        print("Welcome to the Sql Generator  Bot")
        print("="*70)
        print(f"Using model: {self.model}")
        print(f"Ollama server: {self.ollama_url}")
        print("\nType your questions below (type 'exit' or 'quit' to end)")
        print("="*70 + "\n")
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\nGoodbye! May your conversations be as eloquent as Sql Generator's.")
                    break
                
                if not user_input:
                    continue
                
                print("\nSql Generator: ", end="", flush=True)
                response = self.generate_response(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")
                print("Please check your Ollama server connection and try again.")


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Sql Generator  Bot using Ollama LLM"
    )
    parser.add_argument(
        "--url",
        type=str,
        default="http://localhost:11434",
        help="Ollama server URL (default: http://localhost:11434)"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="llama3.2",
        help="Ollama model name (default: llama3.2)"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.8,
        help="Sampling temperature 0.0-1.0 (default: 0.8)"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Maximum tokens in response (default: no limit)"
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default=None,
        help="Single prompt to process (non-interactive mode)"
    )
    parser.add_argument(
        "--template",
        type=str,
        default=None,
        help="Custom prompt template file or string"
    )
    parser.add_argument(
        "--system-prompt",
        type=str,
        default=None,
        help="Custom system prompt file or string"
    )
    
    args = parser.parse_args()
    
    # Load system prompt if provided
    system_prompt = args.system_prompt
    if system_prompt and len(system_prompt) > 200:  # Likely a file path
        try:
            with open(system_prompt, 'r') as f:
                system_prompt = f.read()
        except FileNotFoundError:
            pass  # Treat as direct string
    
    # Load custom template if provided
    custom_template = args.template
    if custom_template:
        try:
            with open(custom_template, 'r') as f:
                custom_template = f.read()
        except FileNotFoundError:
            pass  # Treat as direct string
    
    # Initialize bot
    bot = SqlGeneratorBot(
        ollama_url=args.url,
        model=args.model,
        system_prompt=system_prompt
    )
    
    # Interactive or single prompt mode
    if args.prompt:
        try:
            response = bot.generate_response(
                args.prompt,
                custom_template=custom_template,
                temperature=args.temperature,
                max_tokens=args.max_tokens
            )
            print("\n" + "="*70)
            print("Sql Generator says:")
            print("="*70)
            print(response)
            print("="*70 + "\n")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        bot.chat_interactive()


if __name__ == "__main__":
    main()



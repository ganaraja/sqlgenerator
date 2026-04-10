# sqlgenerator-bot

A bot that generates optimized SQL queries based on user queries and uploaded database schemas

# Sql Generator Bot

A Python program that uses Ollama LLM to generate optimized SQL queries based on user queries and uploaded database schemas.

## Features

- **Schema-Aware SQL Generation**: Upload database schemas for context-aware SQL query generation
- **Verbose & Eloquent Responses**: Generates optimized SQL queries based on user queries
- **Web Interface**: Beautiful Streamlit web app with easy-to-use UI
- **Copy & Clear Functions**: Easy copy-to-clipboard and clear buttons
- **Database Schema Upload**: Support for SQL, DDL, and text schema files
- **Customizable Prompts**: Accepts custom prompts and prompt templates
- **Interactive Chat Mode**: Engage in a conversational interface
- **Single Query Mode**: Process individual prompts via command line
- **Configurable**: Adjust temperature, model, and Ollama server settings via sidebar

## Prerequisites

1. **Ollama Server**: Make sure Ollama is installed and running

   ```bash
   # Install Ollama (if not already installed)
   curl -fsSL https://ollama.ai/install.sh | sh

   # Start Ollama server (usually runs automatically)
   ollama serve

   # Pull a model (e.g., llama3.2)
   ollama pull llama3.2
   ```

2. **Python 3.7+**: Required for running the script

## Installation

1. **Install uv** (fast Python package manager):

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Install dependencies**:

   ```bash
   uv sync
   ```

3. **Run the application**:

   ```bash
   uv run streamlit run app.py
   ```

### Alternative: Using pip

If you prefer to use pip instead of uv:

```bash
pip install requests>=2.31.0 streamlit>=1.28.0
streamlit run app.py
```

### Managing Dependencies with uv

- **Add a new dependency**: `uv add package-name`
- **Remove a dependency**: `uv remove package-name`
- **Update dependencies**: `uv sync --upgrade`
- **View installed packages**: `uv tree`

## Usage

### Web Interface (Recommended)

Launch the Streamlit web app for the best user experience:

```bash
uv run streamlit run app.py
```

Or with pip:

```bash
streamlit run app.py
```

The web interface includes:

- **Text Input**: Enter your questions in a large text area
- **Submit Button**: Generate responses with one click
- **Copy Functionality**: Easily copy responses with a dedicated copy button and text area
- **Clear Button**: Clear both input and output
- **Database Schema Upload**: Upload SQL/DDL files in the sidebar for context-aware queries
- **Schema Preview**: View uploaded schema content in an expandable section
- **Settings Sidebar**: Configure Ollama URL, model, and temperature on the fly

The app will open in your default web browser at `http://localhost:8501`.

### Command Line Options

```
--url URL              Ollama server URL (default: http://localhost:11434)
--model MODEL          Ollama model name (default: llama3.2)
--temperature FLOAT    Sampling temperature 0.0-1.0 (default: 0.8)
--max-tokens INT       Maximum tokens in response (default: no limit)
--prompt TEXT          Single prompt to process (non-interactive mode)
--template FILE        Custom prompt template file or string
--system-prompt FILE   Custom system prompt file or string
```

## Examples

### Example 1: Interactive Session

```bash

======================================================================
Welcome to the SQL GENERATOR Bot
======================================================================
Using model: llama3.2
Ollama server: http://localhost:11434

Type your questions below (type 'exit' or 'quit' to end)
======================================================================
```

## Prompt Templates

You can create custom prompt templates to fine-tune the responses. A template should include `{user_prompt}` placeholder:

```
Please elaborate on the following question with extensive detail,
historical context, and intellectual depth:

{user_prompt}

Provide a comprehensive response...
```

## System Prompt

The default system prompt is designed to generate optimized SQL queries based on user queries and uploaded database schemas:

- **SQL Query Optimizer**: Generates the most efficient, well-structured, and readable SQL queries
- **Schema-Aware**: Uses uploaded database schemas as the primary source for table and column names
- **CTE Usage**: Employs Common Table Expressions (CTEs) via the `WITH` clause for complex queries requiring intermediate calculations, filtering, or ranking
- **Context-Driven**: Adapts behavior based on whether a schema is provided or not

You can override this with `--system-prompt` option.

## Troubleshooting

1. **Connection Error**: Ensure Ollama is running

   ```bash
   ollama serve
   ```

2. **Model Not Found**: Pull the model first

   ```bash
   ollama pull llama3.2
   ```

3. **Slow Responses**: Try a smaller model or adjust `--max-tokens`

## License

This is a fun project for educational purposes.

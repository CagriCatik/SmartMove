#  SmartMove™

> Centralizing the chaos of file organization through elegant protocol suffering.

Introducing the Smart Local File Organizer because nothing says productivity like launching a mini HTTP server to babysit your Downloads folder. A local Ollama LLM now inspects every new file—because trusting built-in filename extensions was obviously too radical. All classification and file moves happen over a “minimal” Model Context Protocol, so you can enjoy the thrill of crafting JSON messages for the sole purpose of relocating PDFs into a subfolder named `Documents`.

This architectural marvel replaces ad-hoc JSON parsing code scattered across scripts with one single `POST /mcp` endpoint that demands infinite testing, endless mock responses, and a swagger definition nobody reads. Custom request and response handling are banished in favor of verbose message types, because modularity and future-proofing are best achieved by reinventing the wheel inside a toy protocol.

Enjoy webhook responses that confirm file relocations, complete with status codes and trace IDs—all to avoid the shocking complexity of an os.rename call. Embrace the overhead. Celebrate the hype. Learn how the latest trending technique can turn “move file” into an enterprise-grade ordeal.

> I’ve implemented this purely for fun—to explore how a local Ollama LLM can be integrated with a minimal MCP interface. It’s less about solving a real problem and more about indulging in the absurdity of protocol design

---

## Overview

This project uses a lightweight JSON-over-HTTP contract to:

1. **Encapsulate every interaction**  
   - The watcher sends either an `agent_step` request (file classification) or a `tool_use` request (file move).  
   - The server replies with an `agent_output` containing exactly the classification or move confirmation.

2. **Decouple components**  
   - The watcher need not know classification details—it speaks MCP.  
   - Ollama (LLM) and the file-moving logic are hidden behind a single `/mcp` endpoint.

3. **Provide observability & extensibility**  
   - All requests and responses follow the same schema—logging, testing, or swapping out Ollama is trivial.  
   - New “tool_use” operations (e.g. “upload_to_cloud”) can be added without touching the watcher.

---

## Architecture

```mermaid
flowchart TB
    subgraph LocalEnvironment
        OllamaLLM["Ollama LLM – port 11434"]
        FastAPI["FastAPI MCP Server – port 8000"]
        Watcher["File Watcher"]
        Filesystem["Local Filesystem Downloads"]
        LogFile["Log File responses.log"]
    end

    Filesystem --> NewFile["New file added → classify & move"]
    NewFile --> Watcher
    Watcher -->|POST agent_step| FastAPI
    FastAPI -->|classify_file request| OllamaLLM
    OllamaLLM -->|category response| FastAPI
    FastAPI -->|log classify action| LogFile
    FastAPI -->|respond category| Watcher
    Watcher -->|POST tool_use| FastAPI
    FastAPI -->|move_file action| Filesystem
    FastAPI -->|log move action| LogFile
    FastAPI -->|respond move confirmation| Watcher
```

---

## Features

- **MCP-compliant endpoint** (`POST /mcp`)
- **Local Ollama integration** (no external APIs)
- **File classification** into Images, Documents, Code, Archives, Others
- **Automatic file moves** via MCP “tool\_use”
- **JSON-line logging** for every classification and move
- **Watcher** powered by Python’s `watchdog`
  
---

## Requirements

- Python 3.8+
- Ollama installed and on your PATH

---

## Setup

```bash
git clone https://github.com/CagriCatik/SmartMove.git
cd SmartMove
python -m venv venv

# Windows PowerShell
.\venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate
pip install -r requirements.txt
```

---

## Run Ollama

```bash
ollama run llama3
```

---

## Run MCP Server

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## Run File Watcher

```bash
python app/watcher.py
```

Drop files into your Downloads folder and watch them be classified and moved.

## Notes

- Uses Ollama’s `/api/chat` for classification prompts.
- All MCP schemas modeled with Pydantic for request/response validation.
- Logs to `responses.log` in JSON-lines format (timestamp, action, input, output).
- Easily extendable with new tools via MCP `tool_use`.
- Entirely local—no cloud dependencies.

## API Documentation

FastAPI auto-generates interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

Use these UIs to explore the /mcp endpoint, view schemas, and issue test requests directly from your browser.

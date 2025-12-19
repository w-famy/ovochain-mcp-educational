# 🥚 Ovochain MCP Educational Server

**Giving Hands to AI: A Reference Implementation for the Model Context Protocol.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-teal)](https://fastapi.tiangolo.com/)

---

### ⚠️ Important Note
**This project is an educational proof-of-concept (PoC).**

It is designed to demonstrate how to connect an AI Agent to a local environment using the **Model Context Protocol (MCP)**.
It is **NOT** the production core used by [Ovochain.io](https://ovochain.io). Our production infrastructure ("The Trust Place") utilizes distributed computation swarms (M3), cryptographic identity tokens, and consensus mechanisms to guarantee authority and security.
**We open-source this simplified version to help developers and CTOs understand the future of Agentic Infrastructure.**

---

## 🚀 Overview

**ovochain-mcp-educational** is a lightweight server that gives "hands" and "eyes" to LLMs (like Claude, Gemini, or OpenAI). It allows them to securely interact with your local development environment.

In the traditional "Chat" paradigm, AI is isolated. It can generate code, but it cannot run it.
With this MCP server, the AI becomes an **Operator**:
- **👀 Eyes**: It can explore the codebase (`fs_search`, `glob`) to understand context before acting.
- **✋ Hands**: It can edit files, run tests, and execute build commands.
- **🧠 Memory**: It manages the Git lifecycle (branching, committing, merging).

## 🏗️ Architecture: Reactive & Scalable

We designed this server to be more than a simple script. It follows an architecture ready for high-concurrency interactions.

### 1. Async Communication (The Interface)
Built on **FastAPI** and **Python `asyncio`**, the server handles JSON-RPC messages and SSE (Server-Sent Events) without blocking the main thread. This ensures the AI remains responsive even when receiving streaming updates.

### 2. The Path to Scalability (Educational Note)
While this version runs on a single node, the architecture decouples the *intent* (API Request) from the *action* (Execution).
- **In this PoC**: Actions are executed locally via subprocess wrappers.
- **In Production (Ovochain Vision)**: This architecture scales by offloading heavy tasks (compilation, complex analysis) to a **Multiprocessing Swarm** or distributed nodes, utilizing the full power of the infrastructure cores while keeping the Agent interface fluid.

## ✨ Key Features

### 1. 📂 Filesystem Module (The "Eyes")
Navigate and modify code with safety guardrails.
- **Secure Scope**: Access is strictly confined to a `ROOT_DIR`. Path traversal attacks (`../../etc/passwd`) are blocked.
- **Deep Search**: Includes `fs_search` (grep-like) and `fs_find_file` (glob-like) to locate relevant code snippets.

### 2. 🐙 Git Module (The "Memory")
Transforms the AI into a project contributor.
- **Workflow**: `branch_create`, `checkout`, `commit` (with signed messages), `merge`.
- **Safety**: The AI can check `status` and `diff` before committing changes.

### 3. ⚡ Execution Module (The "Hands")
- **Allowlist System**: The Agent cannot run arbitrary shell commands. It can only execute tools explicitly whitelisted in `config.yaml` (e.g., `pytest`, `npm test`, `make`).
- **Sanitization**: All inputs are validated to prevent injection attacks.

---

## 🛠️ Installation & Usage

### Prerequisites
- Python 3.10+
- [Poetry](https://python-poetry.org/) (recommended) or `pip`

### 1. Clone & Install
```bash
git clone https://github.com/w-famy/ovochain-mcp-educational.git
cd ovochain-mcp-educational
poetry install
```

### 2. Configure

Create a `config.yaml` file (you can copy the structure below):

```yaml
workspace:
  root: "./workspace_test"  # The sandbox folder for the AI

execution:
  allowed_commands:         # Strict allowlist
    - "ls"
    - "grep"
    - "pytest"
    - "git"
```

### 3. Run

```bash
# Using poetry
poetry run python __main__.py
```

The server will start on `http://0.0.0.0:8000`.
The MCP Manifest is available at `http://localhost:8000/mcp/manifest`.

## 🔗 Connecting to an MCP Client

To use this with the Claude Desktop App or any MCP-compliant client, add this to your client configuration:

```json
{
  "mcpServers": {
    "ovocore-educational": {
      "command": "python",
      "args": ["/absolute/path/to/ovochain-mcp-educational/__main__.py"],
      "env": {
        "PYTHONPATH": "/absolute/path/to/ovochain-mcp-educational"
      }
    }
  }
}
```
*Note: Ensure you use the absolute path to your python executable if not running within the activated virtual environment.*

## 🔮 The Future: Identity & Trust

This tool solves the Capability problem (AI can act). At Ovochain, we are solving the Identity problem (Who is acting?).

In a professional environment, giving an AI root access to Git is dangerous without governance. The next step involves:
- **Identity Tokens**: Proving the AI is acting on your behalf.
- **Cryptographic Mandates**: Signing every commit and action on a ledger.

Read more about our vision for the Trust Place on our blog.

---
*Author: William Famy for Ovochain.*
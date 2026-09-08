# AeroMind — Multi-Agent Autonomous Inspection Intelligence

A portfolio project demonstrating a **simulated** multi-agent AI system for autonomous drone/site inspection, built with LangGraph and local RAG.

> **Important:** This is a **simulated** inspection system. It does **not** control real drones or hardware.

## Acknowledgement

The multi-agent orchestration architecture was initially adapted from the [Azure Cosmos DB LangGraph multi-agent sample](https://github.com/AzureCosmosDB/multi-agent-langgraph) (MIT License, Copyright Microsoft Corporation). AeroMind substantially adapts that pattern into an autonomous inspection domain with local RAG, simulated drone tools, and a safety layer.

## Overview

AeroMind routes operator requests through specialized agents that collaborate via LangGraph handoffs:

```
Operator
   ↓
Mission Router Agent
   ├── Knowledge Agent  → RAG over inspection/safety documents (Chroma)
   ├── Vision Agent     → Mock image analysis (placeholder VLM)
   ├── Mission Agent    → Simulated drone/inspection tools
   └── Safety Agent     → Validates actions, blocks unsafe ops, RTH fallback
   ↓
Final response
```

## Agents

| Agent | Role |
|-------|------|
| **Mission Router** | Classifies intent and transfers to the right specialist |
| **Knowledge** | Answers procedural/safety questions via RAG |
| **Vision** | Analyzes inspection images (mock analyzer in local demo) |
| **Mission** | Executes simulated drone operations (status, missions, waypoints, RTH) |
| **Safety** | Validates proposed actions, enforces battery limits, alerts operator |

## RAG Pipeline

```
Markdown docs (src/app/data/knowledge/)
   → chunking (RecursiveCharacterTextSplitter)
   → embeddings (OpenAI API or local HuggingFace fallback)
   → Chroma vector store (src/app/data/chroma_db/)
   → similarity search
   → retrieved context → LLM
```

Knowledge topics: drone inspection procedures, battery safety, RTH, obstacle handling, inspection safety, operator approval.

## Simulated Tools

| Tool | Description |
|------|-------------|
| `get_drone_status` | Current drone/mission state |
| `get_battery_level` | Battery % and status |
| `get_drone_location` | Simulated GPS/site |
| `search_inspection_knowledge` | RAG retrieval |
| `create_inspection_mission` | Start simulated mission |
| `set_waypoint` | Add mission waypoint |
| `capture_inspection_image` | Simulated image capture |
| `initiate_return_to_home` | Simulated RTH |
| `abort_mission` | Abort active mission |
| `alert_operator` | Operator alert |

## Safety Architecture

- Battery **critical** (<15%): all mission actions rejected; RTH recommended
- Battery **low** (<25%): new missions blocked or require operator approval
- Low-altitude waypoints (<15m): require operator approval via LangGraph `interrupt`
- Safety Agent validates actions before high-risk operations

## Memory

- **LangGraph checkpointing:** `MemorySaver` persists conversation state per `thread_id`
- **Session store:** `src/app/data/sessions.json` tracks drone ID, mission, status, active agent, battery

## Setup

### Prerequisites

- Python 3.10+
- An OpenAI-compatible LLM API key (OpenAI, Azure OpenAI, Ollama, etc.)

### Install

```bash
pip install -r src/app/requirements.txt
```

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `LLM_API_KEY` or `OPENAI_API_KEY` | Yes (for chat) | — | API key for the LLM |
| `LLM_API_BASE` | No | — | OpenAI-compatible base URL (e.g. `http://localhost:11434/v1` for Ollama) |
| `LLM_MODEL` | No | `gpt-4o-mini` | Chat model deployment name |
| `EMBEDDING_MODEL` | No | `text-embedding-3-small` | Embedding model (if using API key) |

If no embedding API key is set, RAG uses a **local keyword fallback** (no cloud required for retrieval tests). With an API key, Chroma vector search is used.

### Run

**Gradio UI (recommended):**

```bash
cd src/app
python ai_chat_bot.py
```

**CLI interactive mode:**

```bash
cd src/app
python multi_agent_service.py
```

### Tests

```bash
pytest tests/ -v
```

## Example Queries

- *"Inspect the north warehouse roof."*
- *"What is the current drone battery?"*
- *"Create an inspection mission for the warehouse."*
- *"What are the return-to-home procedures?"*
- *"Is it safe to continue the mission?"*
- *"Return the drone to base."*
- *"Analyze the image at path/to/roof.jpg"* (mock vision)

## Limitations

- **No real drone control** — all tools are in-memory simulation
- **Mock vision** — `vision.py` uses filename heuristics, not a real VLM
- **LLM required** — agent routing and responses need an external LLM API
- **In-memory checkpoints** — conversation state is not persisted across process restarts (session JSON persists mission state only)
- **Single drone** — one simulated drone per session

## Technologies

- [LangGraph](https://www.langchain.com/langgraph) — multi-agent orchestration
- [LangChain](https://www.langchain.com/) — tools, embeddings, document loading
- [Chroma](https://www.trychroma.com/) — local vector store
- [Gradio](https://www.gradio.app/) — operator chat UI
- OpenAI-compatible LLM APIs

## License

See [LICENSE.md](LICENSE.md) (MIT License, Copyright Microsoft Corporation).

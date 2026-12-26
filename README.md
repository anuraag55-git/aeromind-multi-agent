![AeroMind project banner](assets/project-banner.svg)

# AeroMind — Multi-Agent Inspection Workflow

**A LangGraph-based assistant for simulated drone and site-inspection scenarios, combining specialist agents, local knowledge retrieval and rule-based safety checks.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-2563EB)
![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C)
![Chroma](https://img.shields.io/badge/Chroma-Vector%20Store-6A5ACD)
![Gradio](https://img.shields.io/badge/Gradio-Interface-F97316)

> **Simulation boundary:** This repository does not connect to or control a physical drone. Drone state, location, battery, missions, image capture and return-to-home actions are simulated. The image analyser is a filename-based mock, not a vision model.

## Overview

AeroMind demonstrates how an operator request can be routed through specialised agents for inspection knowledge, image-analysis demonstrations, mission operations and safety validation. A LangGraph workflow coordinates the agents and their tools; a local knowledge base supplies procedural context.

## Architecture

<p align="center">
  <img src="assets/workflow-overview.svg" alt="AEROMIND · MULTI-AGENT INSPECTION — workflow diagram" width="100%">
</p>

```mermaid
flowchart TD
  U[Operator request] --> R[Mission router]
  R --> K[Knowledge agent]
  R --> V[Vision agent]
  R --> M[Mission agent]
  R --> S[Safety agent]
  K --> KB[Knowledge retrieval]
  KB --> CH[(Chroma when embeddings configured)]
  KB --> KW[Keyword fallback]
  V --> MOCK[Filename-based mock analyser]
  M --> SIM[Simulated drone tools]
  S --> RULES[Battery and waypoint checks]
  K --> O[Response]
  V --> O
  M --> O
  S --> O
  O --> H[Operator]
```

### Specialist agents and tools

| Component | Implemented responsibility |
|---|---|
| Mission router | Routes requests to a specialist using LangGraph transfer tools |
| Knowledge agent | Searches inspection, battery, obstacle, return-to-home and approval guidance |
| Vision agent | Calls the mock image analyser and can invoke simulated image capture |
| Mission agent | Reads simulated status, battery and location; creates missions, adds waypoints, captures images, aborts and initiates simulated return-to-home |
| Safety agent | Validates proposed actions and applies battery / altitude rules |
| Human node | Uses LangGraph interrupts to pause for operator input or approval |

### Safety rules in the simulator

- Critical battery is below **15%**; forward mission actions are rejected and return-to-home is recommended.
- The simulator's low-battery threshold is **25%**.
- The minimum battery for mission creation is **30%**.
- Waypoints below **15 metres** require operator approval.
- These are prototype rules, not certified aviation controls.

## Knowledge retrieval

Markdown procedures in `src/app/data/knowledge/` are chunked with `RecursiveCharacterTextSplitter` (400-character chunks with 80-character overlap). When an API key is configured, the implementation creates a Chroma collection using the configured OpenAI-compatible embedding endpoint. Without an API key, it uses a local keyword-scoring fallback. The fallback is useful for deterministic local tests but is not semantic vector search.

## Interfaces and execution

The repository provides a Gradio chat interface and an interactive command-line workflow.

### Prerequisites

- Python 3.10+
- pip
- An OpenAI-compatible chat-model endpoint and API key for agent responses
- Optional embedding endpoint credentials for Chroma-backed retrieval

### Setup

```bash
git clone https://github.com/anuraag55-git/aeromind-multi-agent.git
cd aeromind-multi-agent
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r src/app/requirements.txt
```

Set environment variables in your shell (or a local, untracked `.env` file):

| Variable | Purpose |
|---|---|
| `LLM_API_KEY` or `OPENAI_API_KEY` | API key for the chat model; required for live agent responses |
| `LLM_API_BASE` | Optional OpenAI-compatible API base URL, including a local Ollama-compatible endpoint |
| `LLM_MODEL` | Chat model; defaults to `gpt-4o-mini` |
| `EMBEDDING_MODEL` | Embedding model; defaults to `text-embedding-3-small` |

Do not commit credentials. Chat model access and embedding access are separate concerns; the code falls back to keyword retrieval when no embedding key is present.

### Run the Gradio interface

```bash
cd src/app
python ai_chat_bot.py
```

### Run the CLI

From the repository root:

```bash
cd src/app
python multi_agent_service.py
```

Example prompts:

- `What are the return-to-home procedures?`
- `What is the current simulated battery level?`
- `Create an inspection mission for the north warehouse.`
- `Is a 10-metre waypoint safe?`
- `Return the simulated drone to base.`

## Repository map

```text
.
├── src/app/
│   ├── ai_chat_bot.py          # Gradio chat interface
│   ├── multi_agent_service.py  # LangGraph agents, routing and tools
│   ├── drone_simulator.py      # Simulated state and operations
│   ├── knowledge_base.py       # Chunking, retrieval and Chroma integration
│   ├── vision.py               # Mock image analysis
│   └── data/knowledge/         # Inspection and safety documents
├── tests/                      # Routing, RAG, mission and safety tests
├── assets/                     # Project banner
└── LICENSE.md
```

## Tests and verification

The repository includes tests for graph nodes and routing, knowledge documents and retrieval, mission lifecycle, battery validation and unsafe waypoint rejection.

Run them from the repository root:

```bash
pip install -r src/app/requirements.txt
pytest tests/ -v
```

**Execution status:** This documentation update was based on source and test inspection. The test suite was not executed in the connected GitHub environment; no new pass count is claimed.

## Known limitations

- Drone operations and telemetry are simulated and do not control hardware.
- The vision implementation checks file existence and image extension, then selects mock findings using filename keywords.
- Live chat requires an external model endpoint.
- Chroma embeddings require a configured compatible embedding endpoint; keyword fallback is lexical.
- LangGraph checkpoints use `MemorySaver` and are in-memory. The simulator separately writes session state to `src/app/data/sessions.json`.
- The simulator is a single-drone prototype; it is not an operational flight system.

## Future improvements

- Replace the mock analyser with a validated vision model and explicit image-grounding tests.
- Add persistent LangGraph checkpoint storage.
- Expand scenario, failure-mode and multi-session tests.
- Separate simulator interfaces from a future hardware adapter and add independent safety certification before any real-world use.

## Author

**Popuri Anuraag** · [GitHub](https://github.com/anuraag55-git)

---

*Built to explore agent orchestration, retrieval and safety-aware workflow design — with simulation boundaries stated explicitly.*

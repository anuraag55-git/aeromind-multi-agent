![Project banner](assets/project-banner.svg)

<div align="center">

# AeroMind
### Multi-Agent Autonomous Inspection Intelligence

**A simulated drone/site-inspection assistant built with LangGraph and local Retrieval-Augmented Generation (RAG).**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-2563EB?style=for-the-badge)
![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C?style=for-the-badge)
![Chroma](https://img.shields.io/badge/Chroma-Vector%20Store-6A5ACD?style=for-the-badge)
![Gradio](https://img.shields.io/badge/Gradio-UI-F97316?style=for-the-badge)

</div>

> **Simulation disclaimer:** AeroMind does not control real drones or hardware. Drone status, locations, missions, waypoints and operational actions are simulated.

## Demo Preview

The following recordings are committed demo outputs from the repository. They demonstrate the interactive chatbot and CLI workflows; drone operations shown in the demo are simulated.

### Chat interface

![AeroMind chatbot demo](media/demo-chatbot.gif)

### Command-line workflow

![AeroMind CLI demo](media/demo-cli.gif)

## Overview

AeroMind is a portfolio project demonstrating how specialised AI agents can collaborate on inspection workflows. LangGraph routes an operator's request to agents responsible for knowledge retrieval, visual analysis, mission simulation and safety validation.

The system combines multi-agent orchestration with a local RAG pipeline over inspection and safety documents.

## Architecture

```mermaid
flowchart TD
    U[Operator request] --> R[Mission Router]
    R --> K[Knowledge Agent]
    R --> V[Vision Agent]
    R --> M[Mission Agent]
    R --> S[Safety Agent]
    K --> DB[(Chroma / RAG)]
    V --> MOCK[Mock image analyser]
    M --> SIM[Simulated drone tools]
    S --> CHECK[Safety validation]
    K --> OUT[Final response]
    V --> OUT
    M --> OUT
    S --> OUT
```

## Specialist Agents

| Agent | Responsibility |
|---|---|
| Mission Router | Classifies the request and hands it to a specialist |
| Knowledge Agent | Retrieves inspection and safety guidance through RAG |
| Vision Agent | Performs mock image analysis in the local demo |
| Mission Agent | Uses simulated drone status, mission and waypoint tools |
| Safety Agent | Checks proposed operations, battery thresholds and approval requirements |

## RAG Pipeline

```mermaid
flowchart LR
    A[Inspection and safety documents] --> B[Text chunking]
    B --> C[Embeddings]
    C --> D[(Chroma vector store)]
    D --> E[Similarity retrieval]
    E --> F[Context for Knowledge Agent]
```

The knowledge collection covers inspection procedures, battery safety, return-to-home (RTH), obstacle handling and operator approval. When an embedding API key is unavailable, the project can use its local keyword fallback for retrieval tests.

## Simulated Drone Tools

| Tool | Purpose |
|---|---|
| `get_drone_status` | Read simulated drone and mission state |
| `get_battery_level` | Read simulated battery status |
| `get_drone_location` | Read simulated site/location |
| `search_inspection_knowledge` | Retrieve relevant RAG content |
| `create_inspection_mission` | Create a simulated inspection mission |
| `set_waypoint` | Add a simulated mission waypoint |
| `capture_inspection_image` | Simulate image capture |
| `initiate_return_to_home` | Simulate return-to-home |
| `abort_mission` | Abort a simulated mission |
| `alert_operator` | Issue an operator alert |

## Safety Design

- Critical battery below 15%: mission actions are rejected and return-to-home is recommended.
- Low battery below 25%: new missions are blocked or require operator approval.
- Low-altitude waypoints below 15 metres: operator approval is required through LangGraph interrupt handling.
- The Safety Agent validates proposed actions before higher-risk operations.

These rules apply to the simulated environment and should not be interpreted as certified aviation safety controls.

## Memory and State

- LangGraph `MemorySaver` checkpoints conversation state by `thread_id`.
- A session store at `src/app/data/sessions.json` tracks simulated drone and mission state.
- The documented in-memory checkpoint state does not persist across process restarts; session JSON is used for mission state.

## Getting Started

### Prerequisites

- Python 3.10 or later
- pip
- An OpenAI-compatible LLM API key for chat and agent routing
- Optional embedding API access; local keyword fallback is available for retrieval tests

### 1. Clone

```bash
git clone https://github.com/anuraag55-git/aeromind-multi-agent.git
cd aeromind-multi-agent
```

### 2. Install dependencies

```bash
pip install -r src/app/requirements.txt
```

### 3. Configure environment variables

Set the variables required by your selected LLM provider:

| Variable | Required | Default / Notes |
|---|---|---|
| `LLM_API_KEY` or `OPENAI_API_KEY` | Yes for chat | API key for the selected LLM |
| `LLM_API_BASE` | No | OpenAI-compatible endpoint; can point to a local Ollama endpoint |
| `LLM_MODEL` | No | Defaults to `gpt-4o-mini` |
| `EMBEDDING_MODEL` | No | Defaults to `text-embedding-3-small` when using API embeddings |

Do not commit API keys. If no embedding API key is configured, the local keyword fallback can be used for retrieval tests.

### 4. Run the Gradio interface

```bash
cd src/app
python ai_chat_bot.py
```

### 5. Run the CLI

Alternatively:

```bash
cd src/app
python multi_agent_service.py
```

## Example Requests

- “Inspect the north warehouse roof.”
- “What is the current drone battery?”
- “Create an inspection mission for the warehouse.”
- “What are the return-to-home procedures?”
- “Is it safe to continue the mission?”
- “Return the drone to base.”
- “Analyze the image at path/to/roof.jpg.”

Image analysis is a mock implementation in the local demo; it is not a production vision model.

## Tests

Run the project test suite from the repository root:

```bash
pytest tests/ -v
```

## Limitations

- No real drone or hardware control; operational tools are simulated.
- The local vision module uses filename heuristics rather than a real vision-language model.
- Agent routing and natural-language responses require an external LLM API.
- Conversation checkpoints are in memory and do not persist across process restarts.
- The current simulation supports one drone per session.

## Acknowledgement and License

The multi-agent orchestration pattern was initially adapted from Microsoft's [Azure Cosmos DB LangGraph multi-agent sample](https://github.com/AzureCosmosDB/multi-agent-langgraph), licensed under MIT. AeroMind adapts that pattern for simulated inspection workflows, local RAG and safety validation.

See the repository's [LICENSE.md](LICENSE.md) for the applicable license and attribution.

## Future Work

- Replace mock vision with a configured vision-language model
- Add persistent checkpoint storage
- Expand scenario coverage and automated safety tests
- Introduce explicit telemetry interfaces for future hardware integration

---

<div align="center">

**AeroMind — Coordinating specialised agents for safer inspection workflows.**

</div>

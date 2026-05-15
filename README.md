# 🤖 Agent Creator — Build & Launch AI Agents with AutoGen

> A meta-agent that interprets natural language requests and dynamically designs, configures, and launches specialized AutoGen agents — single agents or collaborative multi-agent teams.

---

## ✨ What It Does

**Agent Creator** is an AI-powered factory for AI agents. You describe what kind of agent you need, and the system:

1. **Designs** the agent(s) — name, role, goal, skills, tools, model config
2. **Previews** the design with editable JSON specs
3. **Launches** the agent(s) on any task you give them
4. **Exports** a standalone Python script you can reuse anywhere

Supports both **single-agent** and **multi-agent group chat** (AutoGen GroupChat) modes.

---

## 🏗️ Architecture

```
agent_creator/
│
├── app.py                    # Gradio UI — main entry point
├── run_agent.py              # CLI entry point
├── requirements.txt
│
├── agents/
│   ├── agent_creator.py      # AgentCreatorAgent — meta-agent (LLM-based design)
│   └── agent_factory.py      # AgentFactory — builds & runs AutoGen agents
│
└── templates/
    └── agent_templates.py    # Pre-built AgentSpec configurations
```

### Core Components

| Component | Description |
|---|---|
| `AgentCreatorAgent` | Uses GPT to parse a natural language request into a structured `AgentSpec` |
| `AgentSpec` | Dataclass defining an agent: name, role, goal, skills, tools, model config |
| `AgentFactory` | Builds `AssistantAgent` / `UserProxyAgent` / `GroupChat` from specs and runs them |
| `Templates` | 8 pre-built agent blueprints ready to use or customize |

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/FatimaChahal/agent-creator.git
cd agent-creator
pip install -r requirements.txt
```

### 2. Set Your API Key

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

Or export it directly:
```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Launch the UI

```bash
python app.py
```

Open `http://localhost:7860` in your browser.

### 4. Or Use the CLI

```bash
# Design from natural language + run
python run_agent.py \
  --request "I need an agent that writes Python unit tests" \
  --task "Write tests for a FastAPI /users endpoint" \
  --api-key sk-...

# Load a template + dry run (preview only)
python run_agent.py \
  --template "🔍 Research Agent" \
  --task "Latest trends in AutoGen and agentic AI" \
  --dry-run
```

---

## 🎨 How to Use the UI

### Tab 1 — Design Agent
- **Natural language**: Describe your use case → AgentCreatorAgent designs the agent(s) automatically
- **Templates**: Pick from 8 ready-made templates for common tasks
- Edit the generated JSON specs before launching

### Tab 2 — Run Agent
- Enter a task → the designed agent(s) execute it
- View the full conversation and a summary

### Tab 3 — Export
- Generate a standalone, ready-to-run Python script for your agent(s)

### Tab 4 — Template Gallery
- Browse all available templates

---

## 📚 Agent Templates

| Template | Mode | Description |
|---|---|---|
| 🔍 Research Agent | Single | Web search, synthesis, sourcing |
| ✍️ Content Writer | Single | Blog posts, articles, reports |
| 💻 Code Developer | Single | Python coding, debugging, docs |
| 🔬 Research + Writer Team | Multi | Research pipeline → polished content |
| 🧠 Code + Critic Team | Multi | Developer + code reviewer |
| 📊 Data Analyst | Single | Statistical analysis, visualization |
| 🌐 GIS & Geospatial Agent | Single | Spatial data, QGIS/PostGIS reasoning |
| 🛡️ Cybersecurity Analyst | Single | Threat detection, vulnerability analysis |
| 🤝 Debate Team | Multi | Two agents argue for and against a position |

---

## 🔧 Extending Agent Creator

### Add a New Template

```python
# templates/agent_templates.py

TEMPLATES["🧪 My Custom Agent"] = {
    "description": "Does something specific and useful.",
    "specs": [
        AgentSpec(
            name="MyAgent",
            role="Brief role description",
            goal="What this agent achieves",
            skills=["skill1", "skill2"],
            tools=["tool1"],
            temperature=0.5,
        )
    ],
    "mode": "single",
}
```

### Build an Agent Programmatically

```python
from agents.agent_factory import AgentFactory, AgentSpec

llm_config = {"model": "gpt-4o-mini", "api_key": "sk-..."}
factory = AgentFactory(llm_config=llm_config)

spec = AgentSpec(
    name="MyResearcher",
    role="Expert researcher in AI and geospatial systems",
    goal="Produce a literature review on federated GIS",
    skills=["research", "synthesis", "academic writing"],
    tools=["web_search"],
    temperature=0.4,
)

result = factory.run_single_agent(spec, task="Survey the literature on federated learning for GIS")
print(result["summary"])
```

### Design an Agent Programmatically

```python
from agents.agent_creator import AgentCreatorAgent

creator = AgentCreatorAgent(api_key="sk-...")
design = creator.design_agents("I need an agent that monitors Twitter for AI news and sends a daily digest")
print(creator.describe_design(design))
```

---

## 🧠 Under the Hood

**Design phase** — `AgentCreatorAgent` sends your natural language request to GPT with a structured prompt that asks it to return a JSON spec. The prompt enforces a strict schema (name, role, goal, skills, tools, temperature, max_rounds).

**Build phase** — `AgentFactory.build_agent()` creates an `autogen.AssistantAgent` with the system prompt generated from the spec.

**Run phase** — For single agents: `UserProxyAgent.initiate_chat()`. For multi-agent: AutoGen `GroupChat` + `GroupChatManager` with `speaker_selection_method="auto"`.

**Export phase** — The spec JSON is transpiled into a clean, standalone Python script.

---

## 🛠️ Tech Stack

- **[AutoGen](https://github.com/microsoft/autogen)** — Multi-agent conversation framework
- **[OpenAI API](https://platform.openai.com/)** — LLM backbone (GPT-4o-mini by default)
- **[Gradio](https://gradio.app/)** — Interactive web UI
- **Python 3.10+** — Dataclasses, type hints, modern syntax

---

## 📋 Requirements

```
pyautogen>=0.2.30
openai>=1.30.0
gradio>=4.36.0
python-dotenv>=1.0.0
```

---

## 🔐 API Key

This project requires an **OpenAI API key** (for both the meta-agent design step and the agent execution step). You can get one at [platform.openai.com](https://platform.openai.com/). Set it in `.env` or pass it via the UI / CLI.

---

## 👩‍💻 Author

**Fatima Chahal** — Postdoctoral Researcher in AI & Geospatial Systems  
[GitHub](https://github.com/FatimaChahal) · [LinkedIn](https://linkedin.com/in/fatima-chahal)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

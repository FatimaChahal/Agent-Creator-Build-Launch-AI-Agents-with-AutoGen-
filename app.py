"""
Agent Creator — Gradio UI
A meta-agent interface for designing, previewing, and launching AutoGen agents.
"""

import os
import json
import time
import gradio as gr

from agent_creator import AgentCreatorAgent
from agent_factory import AgentFactory, AgentSpec
from agent_templates import TEMPLATES, list_templates, template_summary


# ── Helpers ──────────────────────────────────────────────────────────────────

def get_llm_config(api_key: str, model: str = "gpt-4o-mini") -> dict:
    return {
        "model": model,
        "api_key": api_key,
        "timeout": 120,
        "cache_seed": None,
    }


def format_messages(messages: list[dict]) -> str:
    """Format agent conversation messages for display."""
    if not messages:
        return "_No messages yet._"
    lines = []
    for msg in messages:
        role = msg.get("name") or msg.get("role", "Unknown")
        content = msg.get("content", "")
        if content and "TERMINATE" not in content:
            lines.append(f"**[{role}]**\n{content}\n")
    return "\n---\n".join(lines) if lines else "_No content messages._"


# ── Core Actions ──────────────────────────────────────────────────────────────

def design_from_request(api_key: str, user_request: str, state: dict) -> tuple:
    """Use AgentCreatorAgent to design agents from a natural language request."""
    if not user_request.strip():
        return "⚠️ Please describe what you want your agent to do.", "", state

    creator = AgentCreatorAgent(api_key=os.environ.get("GROQ_API_KEY", ""))
    design = creator.design_agents(user_request)
    description = creator.describe_design(design)

    state["current_design"] = design
    state["creator"] = creator

    specs_json = json.dumps(
        [s.to_dict() for s in design["specs"]], indent=2
    )
    return description, specs_json, state


def load_template(template_name: str, state: dict) -> tuple:
    """Load a pre-built template into the current design."""
    if template_name not in TEMPLATES:
        return "⚠️ Template not found.", "", state

    tmpl = TEMPLATES[template_name]
    specs = tmpl["specs"]

    design = {
        "mode": tmpl["mode"],
        "specs": specs,
        "reasoning": f"Template: {template_name} — {tmpl['description']}",
    }
    state["current_design"] = design

    lines = [f"**Mode**: {'Single Agent' if tmpl['mode'] == 'single' else 'Multi-Agent Team'}"]
    lines.append(f"**Template**: {template_name}")
    lines.append(f"**Description**: {tmpl['description']}\n")
    for i, spec in enumerate(specs, 1):
        lines.append(f"### Agent {i}: {spec.name}")
        lines.append(f"- **Role**: {spec.role}")
        lines.append(f"- **Goal**: {spec.goal}")
        lines.append(f"- **Skills**: {', '.join(spec.skills)}")
        lines.append(f"- **Model**: {spec.model} | Temp: {spec.temperature}")
        lines.append("")

    description = "\n".join(lines)
    specs_json = json.dumps([s.to_dict() for s in specs], indent=2)
    return description, specs_json, state


def run_agent(api_key: str, task: str, specs_json: str, state: dict) -> tuple:
    """Run the agent(s) on the given task."""
    if not task.strip():
        return "⚠️ Please provide a task for the agent(s) to complete.", state

    if not api_key.strip():
        return "⚠️ Please enter your OpenAI API key.", state

    design = state.get("current_design")
    if not design:
        return "⚠️ Please design or load an agent first.", state

    try:
        # Allow user to edit specs_json
        specs_data = json.loads(specs_json)
        specs = [AgentSpec(**{k: v for k, v in s.items() if k in AgentSpec.__dataclass_fields__})
                 for s in specs_data]
    except Exception as e:
        return f"⚠️ Error parsing agent specs: {e}", state

    llm_config = get_llm_config(api_key)
    factory = AgentFactory(llm_config=llm_config)

    try:
        if design.get("mode") == "multi" and len(specs) > 1:
            result = factory.run_multi_agent(specs, task)
        else:
            result = factory.run_single_agent(specs[0], task)

        state["last_result"] = result
        output = f"## ✅ Task Complete\n\n**Summary**:\n{result['summary']}\n\n---\n\n## Full Conversation\n\n"
        output += format_messages(result.get("messages", []))
        return output, state

    except Exception as e:
        return f"❌ Error running agent: {e}", state


def export_agent(specs_json: str, state: dict) -> str:
    """Export the current agent design as a Python file."""
    design = state.get("current_design")
    if not design:
        return "⚠️ No agent design to export."

    try:
        specs_data = json.loads(specs_json)
    except Exception:
        return "⚠️ Invalid specs JSON."

    lines = [
        '"""',
        "Auto-generated Agent — Created with Agent Creator",
        '"""',
        "",
        "import os",
        "import autogen",
        "from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager",
        "",
        "API_KEY = os.environ.get('GROQ_API_KEY', '')",
        "",
        "LLM_CONFIG = {",
        '    "model": "gpt-4o-mini",',
        '    "api_key": API_KEY,',
        "}",
        "",
    ]

    agent_var_names = []
    for spec in specs_data:
        var_name = spec["name"].replace(" ", "_").lower()
        agent_var_names.append(var_name)
        skills = "\n".join(f"- {s}" for s in spec.get("skills", []))
        tools = "\n".join(f"- {t}" for t in spec.get("tools", []))
        system_msg = (
            f"You are {spec['name']}, a specialized AI agent.\\n\\n"
            f"## Your Role\\n{spec['role']}\\n\\n"
            f"## Your Goal\\n{spec['goal']}\\n\\n"
            f"## Your Skills\\n{skills}\\n\\n"
            f"## Available Tools\\n{tools}\\n\\n"
            f"When done, say TERMINATE."
        )
        lines += [
            f"{var_name} = AssistantAgent(",
            f'    name="{spec["name"]}",',
            f'    system_message="""{system_msg}""",',
            f"    llm_config={{**LLM_CONFIG, 'temperature': {spec.get('temperature', 0.7)}}},",
            ")",
            "",
        ]

    lines += [
        "user_proxy = UserProxyAgent(",
        '    name="UserProxy",',
        '    human_input_mode="NEVER",',
        "    max_consecutive_auto_reply=10,",
        "    is_termination_msg=lambda msg: 'TERMINATE' in msg.get('content', ''),",
        "    code_execution_config={'use_docker': False},",
        ")",
        "",
        "TASK = 'Enter your task here'",
        "",
    ]

    if len(specs_data) == 1:
        lines += [
            f"user_proxy.initiate_chat({agent_var_names[0]}, message=TASK)",
        ]
    else:
        lines += [
            "group_chat = GroupChat(",
            f"    agents=[user_proxy, {', '.join(agent_var_names)}],",
            "    messages=[],",
            "    max_round=15,",
            ")",
            "manager = GroupChatManager(groupchat=group_chat, llm_config=LLM_CONFIG)",
            "user_proxy.initiate_chat(manager, message=TASK)",
        ]

    return "\n".join(lines)


# ── UI ────────────────────────────────────────────────────────────────────────

CSS = """
:root {
    --primary: #6C63FF;
    --accent: #FF6584;
    --bg: #0F0F1A;
    --surface: #1A1A2E;
    --border: #2A2A4A;
    --text: #E8E8F0;
    --muted: #8888AA;
}

body { background: var(--bg) !important; }

.gradio-container {
    background: var(--bg) !important;
    max-width: 1200px !important;
    font-family: 'IBM Plex Mono', monospace !important;
}

.header-box {
    background: linear-gradient(135deg, #1A1A2E 0%, #16213E 50%, #0F3460 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 1.5rem;
    text-align: center;
}

.gr-button-primary {
    background: linear-gradient(135deg, var(--primary), #9C63FF) !important;
    border: none !important;
    color: white !important;
    font-weight: 600 !important;
}

.gr-button-secondary {
    background: transparent !important;
    border: 1px solid var(--primary) !important;
    color: var(--primary) !important;
}

.gr-tab-item { color: var(--muted) !important; }
.gr-tab-item.selected { color: var(--primary) !important; border-bottom: 2px solid var(--primary) !important; }
"""

def build_ui():
    with gr.Blocks(
        title="🤖 Agent Creator",
        theme=gr.themes.Base(
            primary_hue="violet",
            neutral_hue="slate",
            font=gr.themes.GoogleFont("IBM Plex Mono"),
        ),
        css=CSS,
    ) as demo:

        state = gr.State({})

        gr.HTML("""
        <div class="header-box">
            <h1 style="font-size:2.5rem; margin:0; background: linear-gradient(135deg, #6C63FF, #FF6584);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                🤖 Agent Creator
            </h1>
            <p style="color:#8888AA; margin-top:0.5rem; font-size:1rem;">
                Design, build & launch AutoGen agents — from natural language to running AI
            </p>
        </div>
        """)

        with gr.Row():
            api_key = gr.Textbox(
                label="🔑 OpenAI API Key",
                placeholder="sk-...",
                type="password",
                scale=2,
            )
            model_choice = gr.Dropdown(
                choices=["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
                value="gpt-4o-mini",
                label="Model",
                scale=1,
            )

        with gr.Tabs():

            # ── Tab 1: Design ─────────────────────────────────────────────
            with gr.TabItem("🎨 Design Agent"):
                gr.Markdown("### Describe what you want your agent to do")
                with gr.Row():
                    with gr.Column(scale=2):
                        user_request = gr.Textbox(
                            label="Your request",
                            placeholder="e.g. I need an agent that researches AI papers and writes a weekly digest...",
                            lines=4,
                        )
                        design_btn = gr.Button("✨ Design Agent(s)", variant="primary")

                    with gr.Column(scale=1):
                        gr.Markdown("### Or load a template")
                        template_dropdown = gr.Dropdown(
                            choices=list_templates(),
                            label="Templates",
                            value=None,
                        )
                        load_template_btn = gr.Button("📂 Load Template", variant="secondary")

                agent_description = gr.Markdown(label="Agent Design")
                specs_json_box = gr.Code(
                    label="📋 Agent Specs (editable JSON)",
                    language="json",
                    lines=20,
                )

            # ── Tab 2: Run ────────────────────────────────────────────────
            with gr.TabItem("🚀 Run Agent"):
                gr.Markdown("### Give your agent(s) a task to complete")
                task_input = gr.Textbox(
                    label="Task",
                    placeholder="e.g. Research the latest advances in federated learning and write a 300-word summary.",
                    lines=3,
                )
                run_btn = gr.Button("▶ Launch Agent(s)", variant="primary")
                run_output = gr.Markdown(label="Agent Output")

            # ── Tab 3: Export ─────────────────────────────────────────────
            with gr.TabItem("📤 Export"):
                gr.Markdown("### Export your agent design as a standalone Python script")
                export_btn = gr.Button("⬇ Generate Python Script", variant="secondary")
                export_output = gr.Code(label="Generated Agent Script", language="python", lines=40)

            # ── Tab 4: Gallery ────────────────────────────────────────────
            with gr.TabItem("📚 Template Gallery"):
                gr.Markdown("### Available Agent Templates\n" + template_summary())

        # ── Event bindings ────────────────────────────────────────────────
        design_btn.click(
            design_from_request,
            inputs=[api_key, user_request, state],
            outputs=[agent_description, specs_json_box, state],
        )

        load_template_btn.click(
            load_template,
            inputs=[template_dropdown, state],
            outputs=[agent_description, specs_json_box, state],
        )

        run_btn.click(
            run_agent,
            inputs=[api_key, task_input, specs_json_box, state],
            outputs=[run_output, state],
        )

        export_btn.click(
            export_agent,
            inputs=[specs_json_box, state],
            outputs=[export_output],
        )

    return demo


if __name__ == "__main__":
    app = build_ui()
    app.launch(share=False, server_name="0.0.0.0", server_port=7860)

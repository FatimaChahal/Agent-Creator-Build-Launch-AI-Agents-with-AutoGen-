"""
AgentCreatorAgent: interprets natural language requests and generates AgentSpecs.
"""

import json
import os
from typing import Optional
from groq import Groq

from agent_factory import AgentSpec


CREATOR_SYSTEM_PROMPT = """You are AgentArchitect, an expert AI systems designer.
Your job is to analyze a user's request and produce a precise JSON specification
for one or more AutoGen agents that can fulfill it.

## Output Format
Always respond with valid JSON only — no explanation, no markdown fences.

### For a SINGLE agent:
{
  "mode": "single",
  "agents": [
    {
      "name": "AgentName",
      "role": "One-sentence role description",
      "goal": "What this agent is trying to achieve",
      "skills": ["skill1", "skill2", "skill3"],
      "tools": ["tool1", "tool2"],
      "model": "llama3-70b-8192",
      "temperature": 0.7,
      "max_rounds": 10
    }
  ],
  "reasoning": "Brief explanation of why this agent design fits the request"
}

### For MULTIPLE agents (team):
{
  "mode": "multi",
  "agents": [...],
  "reasoning": "Why this team composition is optimal"
}
"""


class AgentCreatorAgent:
    def __init__(self, api_key: Optional[str] = None, model: str = "llama3-70b-8192"):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY", "")
        self.model = model
        self.client = Groq(api_key=self.api_key) if self.api_key else None
        self.design_history = []

    def design_agents(self, user_request: str) -> dict:
        if not self.client:
            return self._mock_design(user_request)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": CREATOR_SYSTEM_PROMPT},
                {"role": "user", "content": f"Design agents for this request:\n\n{user_request}"},
            ],
            temperature=0.4,
        )

        raw = response.choices[0].message.content
        plan = json.loads(raw)
        specs = [AgentSpec(**{k: v for k, v in a.items() if k in AgentSpec.__dataclass_fields__})
                 for a in plan.get("agents", [])]

        result = {
            "mode": plan.get("mode", "single"),
            "specs": specs,
            "reasoning": plan.get("reasoning", ""),
            "raw_plan": plan,
        }
        self.design_history.append({"request": user_request, "result": result})
        return result

    def describe_design(self, design: dict) -> str:
        lines = []
        lines.append(f"**Mode**: {'Single Agent' if design['mode'] == 'single' else 'Multi-Agent Team'}")
        lines.append(f"**Reasoning**: {design['reasoning']}\n")
        for i, spec in enumerate(design["specs"], 1):
            lines.append(f"### Agent {i}: {spec.name}")
            lines.append(f"- **Role**: {spec.role}")
            lines.append(f"- **Goal**: {spec.goal}")
            lines.append(f"- **Skills**: {', '.join(spec.skills)}")
            lines.append(f"- **Model**: {spec.model} | Temp: {spec.temperature}")
            lines.append("")
        return "\n".join(lines)

    def _mock_design(self, user_request: str) -> dict:
        lower = user_request.lower()
        if any(kw in lower for kw in ["research", "write", "article"]):
            specs = [
                AgentSpec(name="ResearchAgent", role="Gathers information", goal="Produce a research summary",
                          skills=["research", "synthesis"], tools=["web_search"], temperature=0.4),
                AgentSpec(name="WriterAgent", role="Writes content", goal="Produce polished content",
                          skills=["writing", "editing"], tools=["text_editor"], temperature=0.8),
            ]
            return {"mode": "multi", "specs": specs, "reasoning": "Research + writing pipeline."}
        else:
            specs = [AgentSpec(name="GeneralistAgent", role="Handles diverse tasks",
                               goal=f"Fulfill: {user_request[:100]}", skills=["reasoning"], temperature=0.7)]
            return {"mode": "single", "specs": specs, "reasoning": "Single generalist agent."}

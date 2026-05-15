"""
AgentFactory: Dynamically builds and launches AutoGen agents based on a specification.
"""

import json
import os
from dataclasses import dataclass, field, asdict
from typing import Any

import autogen
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager


@dataclass
class AgentSpec:
    """Specification for a new agent to be created."""
    name: str
    role: str
    goal: str
    skills: list[str] = field(default_factory=list)
    tools: list[str] = field(default_factory=list)
    model: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_rounds: int = 10

    def to_system_prompt(self) -> str:
        skills_str = "\n".join(f"- {s}" for s in self.skills) if self.skills else "- General reasoning"
        tools_str = "\n".join(f"- {t}" for t in self.tools) if self.tools else "- None specified"
        return (
            f"You are {self.name}, a specialized AI agent.\n\n"
            f"## Your Role\n{self.role}\n\n"
            f"## Your Goal\n{self.goal}\n\n"
            f"## Your Skills\n{skills_str}\n\n"
            f"## Available Tools\n{tools_str}\n\n"
            "Be precise, focused, and always work toward your goal. "
            "When a task is complete, say TERMINATE."
        )

    def to_dict(self) -> dict:
        return asdict(self)


class AgentFactory:
    """
    Builds AutoGen agents from AgentSpec definitions.
    Supports single agents, pairs, and multi-agent group chats.
    """

    def __init__(self, llm_config: dict):
        self.llm_config = llm_config
        self.created_agents: list[dict] = []

    def build_agent(self, spec: AgentSpec) -> AssistantAgent:
        """Build a single AssistantAgent from a spec."""
        agent_llm_config = {
            **self.llm_config,
            "temperature": spec.temperature,
        }
        agent = AssistantAgent(
            name=spec.name.replace(" ", "_"),
            system_message=spec.to_system_prompt(),
            llm_config=agent_llm_config,
        )
        self.created_agents.append({
            "name": spec.name,
            "role": spec.role,
            "goal": spec.goal,
            "spec": spec.to_dict(),
        })
        return agent

    def build_user_proxy(self, name: str = "UserProxy", human_input_mode: str = "NEVER") -> UserProxyAgent:
        """Build a UserProxyAgent for running tasks."""
        return UserProxyAgent(
            name=name,
            human_input_mode=human_input_mode,
            max_consecutive_auto_reply=10,
            is_termination_msg=lambda msg: "TERMINATE" in msg.get("content", ""),
            code_execution_config={"use_docker": False},
        )

    def build_group_chat(self, specs: list[AgentSpec], task: str) -> tuple[GroupChat, GroupChatManager]:
        """Build a multi-agent group chat from multiple specs."""
        agents = [self.build_agent(spec) for spec in specs]
        user_proxy = self.build_user_proxy(human_input_mode="NEVER")

        group_chat = GroupChat(
            agents=[user_proxy] + agents,
            messages=[],
            max_round=max(spec.max_rounds for spec in specs),
            speaker_selection_method="auto",
        )
        manager = GroupChatManager(
            groupchat=group_chat,
            llm_config=self.llm_config,
        )
        return group_chat, manager, user_proxy

    def run_single_agent(self, spec: AgentSpec, task: str) -> dict:
        """Run a single agent on a task and return the conversation."""
        agent = self.build_agent(spec)
        proxy = self.build_user_proxy()
        proxy.initiate_chat(agent, message=task)
        messages = agent.chat_messages.get(proxy, [])
        return {
            "agent": spec.name,
            "task": task,
            "messages": messages,
            "summary": self._extract_summary(messages),
        }

    def run_multi_agent(self, specs: list[AgentSpec], task: str) -> dict:
        """Run a multi-agent group chat on a task."""
        group_chat, manager, proxy = self.build_group_chat(specs, task)
        proxy.initiate_chat(manager, message=task)
        return {
            "agents": [s.name for s in specs],
            "task": task,
            "messages": group_chat.messages,
            "summary": self._extract_summary(group_chat.messages),
        }

    def _extract_summary(self, messages: list[dict]) -> str:
        """Extract last meaningful message as summary."""
        for msg in reversed(messages):
            content = msg.get("content", "")
            if content and "TERMINATE" not in content:
                return content[:500] + ("..." if len(content) > 500 else "")
        return "No summary available."

    def list_created_agents(self) -> list[dict]:
        return self.created_agents

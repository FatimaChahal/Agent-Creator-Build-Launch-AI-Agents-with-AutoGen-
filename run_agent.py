"""
CLI entry point for Agent Creator.
Run agents directly from the command line without the Gradio UI.

Usage:
    python run_agent.py --request "Build me a research agent" --task "Summarize federated learning" --api-key sk-...
    python run_agent.py --template "🔍 Research Agent" --task "Latest GIS trends 2024" --api-key sk-...
"""

import argparse
import json
import os
import sys

from agents.agent_creator import AgentCreatorAgent
from agents.agent_factory import AgentFactory
from templates.agent_templates import TEMPLATES, list_templates


def main():
    parser = argparse.ArgumentParser(
        description="Agent Creator CLI — Design and launch AutoGen agents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--request", type=str, help="Natural language request to design an agent")
    parser.add_argument("--template", type=str, help=f"Template name. Available: {', '.join(list_templates())}")
    parser.add_argument("--task", type=str, required=True, help="Task for the agent(s) to complete")
    parser.add_argument("--api-key", type=str, default=os.environ.get("OPENAI_API_KEY", ""))
    parser.add_argument("--model", type=str, default="gpt-4o-mini")
    parser.add_argument("--dry-run", action="store_true", help="Print agent design without running")
    args = parser.parse_args()

    if not args.request and not args.template:
        print("❌ Please provide --request or --template")
        sys.exit(1)

    print("\n" + "="*60)
    print("🤖  AGENT CREATOR")
    print("="*60)

    llm_config = {"model": args.model, "api_key": args.api_key}
    factory = AgentFactory(llm_config=llm_config)

    if args.template:
        if args.template not in TEMPLATES:
            print(f"❌ Unknown template: {args.template}")
            print(f"Available: {', '.join(list_templates())}")
            sys.exit(1)
        tmpl = TEMPLATES[args.template]
        specs = tmpl["specs"]
        mode = tmpl["mode"]
        print(f"\n📂 Template: {args.template}")
        print(f"   {tmpl['description']}")
    else:
        creator = AgentCreatorAgent(api_key=args.api_key, model=args.model)
        print(f"\n✨ Designing agent(s) for: {args.request}")
        design = creator.design_agents(args.request)
        specs = design["specs"]
        mode = design["mode"]
        print(f"\n{creator.describe_design(design)}")

    print(f"\n📋 Agents: {', '.join(s.name for s in specs)}")
    print(f"   Mode: {mode}")

    if args.dry_run:
        print("\n[Dry run — not executing]")
        return

    print(f"\n🚀 Launching agent(s) with task:\n   {args.task}\n")
    print("="*60)

    if mode == "multi" and len(specs) > 1:
        result = factory.run_multi_agent(specs, args.task)
    else:
        result = factory.run_single_agent(specs[0], args.task)

    print("\n✅ RESULT SUMMARY:")
    print(result["summary"])
    print("\n" + "="*60)


if __name__ == "__main__":
    main()

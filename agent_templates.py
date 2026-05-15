"""
Agent Templates: Pre-built AgentSpec configurations for common use cases.
Users can load these as starting points and customize them.
"""

from agent_factory import AgentSpec


TEMPLATES: dict[str, dict] = {

    "🔍 Research Agent": {
        "description": "Searches, reads, and synthesizes information on any topic.",
        "specs": [
            AgentSpec(
                name="ResearchAgent",
                role="Expert researcher who gathers, validates, and synthesizes information",
                goal="Produce a thorough, accurate, and well-sourced research report",
                skills=["web search", "source evaluation", "information synthesis", "citation"],
                tools=["web_search", "pdf_reader", "text_summarizer"],
                temperature=0.4,
                max_rounds=12,
            )
        ],
        "mode": "single",
    },

    "✍️ Content Writer": {
        "description": "Creates blog posts, articles, reports, and other written content.",
        "specs": [
            AgentSpec(
                name="ContentWriterAgent",
                role="Professional content writer specializing in engaging, SEO-optimized content",
                goal="Produce high-quality written content tailored to the target audience",
                skills=["content writing", "SEO", "audience analysis", "editing", "storytelling"],
                tools=["text_editor", "grammar_checker"],
                temperature=0.8,
                max_rounds=8,
            )
        ],
        "mode": "single",
    },

    "💻 Code Developer": {
        "description": "Writes, debugs, and reviews Python code.",
        "specs": [
            AgentSpec(
                name="CoderAgent",
                role="Senior software engineer with expertise in Python and best practices",
                goal="Write clean, efficient, well-tested, and documented code",
                skills=["Python", "algorithms", "debugging", "testing", "documentation"],
                tools=["code_executor", "python_interpreter", "linter"],
                temperature=0.2,
                max_rounds=15,
            )
        ],
        "mode": "single",
    },

    "🔬 Research + Writer Team": {
        "description": "Two-agent team: one researches, one writes. Great for articles and reports.",
        "specs": [
            AgentSpec(
                name="ResearchAgent",
                role="Gathers and organizes comprehensive information on the topic",
                goal="Deliver a structured research brief with key facts, data, and sources",
                skills=["web research", "fact extraction", "source validation", "note-taking"],
                tools=["web_search", "pdf_reader"],
                temperature=0.4,
                max_rounds=10,
            ),
            AgentSpec(
                name="WriterAgent",
                role="Transforms research briefs into polished, engaging content",
                goal="Produce publication-ready content based on the research provided",
                skills=["writing", "narrative structure", "audience adaptation", "editing"],
                tools=["text_editor"],
                temperature=0.8,
                max_rounds=10,
            ),
        ],
        "mode": "multi",
    },

    "🧠 Code + Critic Team": {
        "description": "Developer writes code; Critic reviews for bugs, security, and quality.",
        "specs": [
            AgentSpec(
                name="DeveloperAgent",
                role="Writes functional and efficient code based on requirements",
                goal="Implement a working, well-structured solution",
                skills=["Python", "software design", "algorithms", "testing"],
                tools=["code_executor", "python_interpreter"],
                temperature=0.3,
                max_rounds=12,
            ),
            AgentSpec(
                name="CriticAgent",
                role="Reviews code for bugs, security vulnerabilities, and quality issues",
                goal="Provide a detailed code review with actionable improvement suggestions",
                skills=["code review", "security analysis", "best practices", "refactoring"],
                tools=["linter", "static_analyzer"],
                temperature=0.3,
                max_rounds=12,
            ),
        ],
        "mode": "multi",
    },

    "📊 Data Analyst": {
        "description": "Analyzes datasets, identifies patterns, and produces insights.",
        "specs": [
            AgentSpec(
                name="DataAnalystAgent",
                role="Expert data analyst specializing in statistical analysis and visualization",
                goal="Extract meaningful insights from data and present findings clearly",
                skills=["data analysis", "statistics", "Python/pandas", "visualization", "reporting"],
                tools=["python_interpreter", "data_loader", "chart_generator"],
                temperature=0.3,
                max_rounds=12,
            )
        ],
        "mode": "single",
    },

    "🌐 GIS & Geospatial Agent": {
        "description": "Processes, analyzes, and reasons about geospatial data.",
        "specs": [
            AgentSpec(
                name="GISAgent",
                role="Geospatial data specialist with expertise in GIS analysis and spatial reasoning",
                goal="Analyze geospatial datasets and produce actionable spatial insights",
                skills=["GIS analysis", "spatial reasoning", "QGIS/PostGIS", "remote sensing", "data visualization"],
                tools=["python_interpreter", "geospatial_toolkit", "map_renderer"],
                temperature=0.4,
                max_rounds=12,
            )
        ],
        "mode": "single",
    },

    "🛡️ Cybersecurity Analyst": {
        "description": "Detects threats, analyzes vulnerabilities, and produces security reports.",
        "specs": [
            AgentSpec(
                name="ThreatAnalystAgent",
                role="Cybersecurity expert specializing in threat detection and vulnerability analysis",
                goal="Identify, assess, and document security threats with remediation recommendations",
                skills=["threat analysis", "vulnerability assessment", "MITRE ATT&CK", "log analysis", "reporting"],
                tools=["log_parser", "threat_intel_db", "vulnerability_scanner"],
                temperature=0.3,
                max_rounds=10,
            )
        ],
        "mode": "single",
    },

    "🤝 Debate Team": {
        "description": "Two agents debate a topic: one argues for, one argues against.",
        "specs": [
            AgentSpec(
                name="ProponentAgent",
                role="Argues strongly in favor of the given position with evidence and logic",
                goal="Build the most compelling case FOR the position",
                skills=["argumentation", "research", "persuasion", "rhetoric", "counterargument"],
                tools=["web_search"],
                temperature=0.7,
                max_rounds=15,
            ),
            AgentSpec(
                name="OpponentAgent",
                role="Challenges the position with rigorous counter-arguments and evidence",
                goal="Build the most compelling case AGAINST the position",
                skills=["critical thinking", "counter-argumentation", "research", "logic"],
                tools=["web_search"],
                temperature=0.7,
                max_rounds=15,
            ),
        ],
        "mode": "multi",
    },
}


def get_template(name: str) -> dict | None:
    return TEMPLATES.get(name)


def list_templates() -> list[str]:
    return list(TEMPLATES.keys())


def template_summary() -> str:
    lines = []
    for name, tmpl in TEMPLATES.items():
        lines.append(f"**{name}** — {tmpl['description']}")
    return "\n".join(lines)

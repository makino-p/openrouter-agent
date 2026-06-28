"""Project generator — creates full project structure from a task description."""

import json
import os
import re
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

from config import OUTPUT_DIR

_console = Console()

_PLAN_SYSTEM = """You are a senior software architect and developer.
Given a task, output a JSON project plan (no markdown, raw JSON only) with this exact schema:
{
  "project_name": "kebab-case-name",
  "description": "one sentence description",
  "tech_stack": ["Python", "FastAPI", "..."],
  "files": [
    {"path": "relative/path/file.ext", "description": "what this file does"}
  ],
  "setup_instructions": "brief setup steps"
}
Include ALL files needed for a complete, runnable project: source files, config, requirements/package.json, Dockerfile if relevant, .env.example, README.md.
No extra text — only the JSON object."""

_FILE_SYSTEM = """You are an expert developer. Generate the complete, production-ready content for the file described below.
Output ONLY the raw file content — no markdown fences, no explanations, no comments about the task.
The code must be correct, complete, and immediately usable."""


def _strip_fences(text: str) -> str:
    """Remove leading/trailing markdown code fences that some models add."""
    text = text.strip()
    text = re.sub(r"^```[a-zA-Z0-9_+-]*\n?", "", text)
    text = re.sub(r"\n?```\s*$", "", text)
    return text.strip() + "\n"


def _extract_json(text: str) -> dict:
    """Parse JSON from LLM output, stripping any accidental markdown."""
    text = text.strip()
    # Strip ```json ... ``` if present
    text = re.sub(r"^```[a-z]*\n?", "", text)
    text = re.sub(r"\n?```$", "", text)
    return json.loads(text.strip())


def generate_project(
    task: str,
    client,
    caveman: bool = False,
    show_tokens: bool = True,
    model: str | None = None,
) -> Path:
    from src.token_counter import estimate_project_tokens, build_report

    if show_tokens:
        est = estimate_project_tokens(task, _PLAN_SYSTEM)
        build_report(est["input"], est["output"], model or client.model, task_label="Project Generation")

    _console.print(Panel(f"[bold cyan]Task:[/bold cyan] {task}", title="Generating Project"))

    # --- Pass 1: get project structure ---
    _console.print("\n[bold yellow]Pass 1:[/bold yellow] Planning project structure...\n")
    plan_messages = [
        {"role": "system", "content": _PLAN_SYSTEM},
        {"role": "user", "content": f"Task: {task}"},
    ]
    plan_raw = client.chat(plan_messages, caveman=caveman, silent=False)

    try:
        plan = _extract_json(plan_raw)
    except json.JSONDecodeError as e:
        _console.print(f"[red]Failed to parse project plan JSON: {e}[/red]")
        _console.print("[dim]Raw output:[/dim]", plan_raw[:500])
        raise

    project_name = plan["project_name"]
    files = plan["files"]
    output_path = Path(OUTPUT_DIR) / project_name
    output_path.mkdir(parents=True, exist_ok=True)

    _console.print(f"\n[green]Project:[/green] {project_name}")
    _console.print(f"[green]Stack:[/green] {', '.join(plan.get('tech_stack', []))}")
    _console.print(f"[green]Files:[/green] {len(files)} files to generate\n")

    # --- Pass 2: generate each file ---
    _console.print("[bold yellow]Pass 2:[/bold yellow] Generating files...\n")
    for i, file_info in enumerate(files, 1):
        rel_path = file_info["path"]
        description = file_info.get("description", "")
        _console.print(f"[dim]({i}/{len(files)})[/dim] [cyan]{rel_path}[/cyan] — {description}")

        file_messages = [
            {"role": "system", "content": _FILE_SYSTEM},
            {
                "role": "user",
                "content": (
                    f"Project: {project_name}\n"
                    f"Description: {plan['description']}\n"
                    f"Tech stack: {', '.join(plan.get('tech_stack', []))}\n\n"
                    f"Generate file: {rel_path}\n"
                    f"Purpose: {description}"
                ),
            },
        ]
        content = client.chat(file_messages, caveman=caveman, silent=True)
        content = _strip_fences(content)

        full_path = output_path / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content)
        _console.print(f"  [green]✓[/green] Written ({len(content)} chars)")

    # Write setup instructions
    setup_path = output_path / "SETUP.md"
    setup_path.write_text(
        f"# {project_name}\n\n{plan.get('description', '')}\n\n"
        f"## Setup\n\n{plan.get('setup_instructions', '')}\n"
    )

    _console.print(
        Panel(
            f"[bold green]Project created at:[/bold green] [cyan]{output_path.resolve()}[/cyan]\n"
            f"Files generated: {len(files) + 1}",
            title="Done",
        )
    )
    return output_path

"""Upwork job offer analyzer — classifies AI feasibility of a project."""

import json
import re
import httpx
from bs4 import BeautifulSoup
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from config import SCRAPE_HEADERS

_console = Console()

_SYSTEM = """You are an expert software developer and AI agent evaluator.
Analyze the Upwork job posting and determine if an AI coding agent can build the full project automatically.

Return ONLY a raw JSON object (no markdown) with this exact schema:
{
  "feasibility": "full|partial|not_feasible",
  "confidence": 0.0,
  "reasoning": "concise explanation",
  "estimated_hours": 0,
  "required_skills": [],
  "blockers": [],
  "recommendation": "short actionable recommendation"
}

feasibility levels:
- "full": AI can generate the complete working project with no human intervention needed
- "partial": AI can generate most of the project but some parts need human work (design, external integrations, proprietary data)
- "not_feasible": requires domain expertise, physical work, proprietary systems, or creative direction AI cannot provide

Be realistic. Consider: vague requirements, need for design assets, third-party API credentials, legal compliance, real-time data, specialized hardware."""


def _fetch_upwork_text(url: str) -> str:
    """Attempt to fetch and extract text from an Upwork job URL."""
    try:
        response = httpx.get(url, headers=SCRAPE_HEADERS, timeout=15, follow_redirects=True)
        response.raise_for_status()
    except httpx.HTTPError as e:
        _console.print(f"[yellow]Warning: Could not fetch URL ({e}). Falling back to URL as text.[/yellow]")
        return url

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove script/style noise
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()

    # Try Upwork-specific selectors first
    for selector in [
        "[data-test='Description']",
        ".job-description",
        "article",
        "main",
    ]:
        el = soup.select_one(selector)
        if el:
            return el.get_text(separator="\n", strip=True)[:8000]

    return soup.get_text(separator="\n", strip=True)[:8000]


def _extract_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r"^```[a-z]*\n?", "", text)
    text = re.sub(r"\n?```$", "", text)
    return json.loads(text.strip())


_FEASIBILITY_COLORS = {
    "full": "bold green",
    "partial": "bold yellow",
    "not_feasible": "bold red",
}
_FEASIBILITY_LABELS = {
    "full": "FULLY AUTOMATABLE",
    "partial": "PARTIALLY AUTOMATABLE",
    "not_feasible": "NOT FEASIBLE FOR AI",
}


def _print_result(result: dict, job_snippet: str) -> None:
    feasibility = result.get("feasibility", "unknown")
    color = _FEASIBILITY_COLORS.get(feasibility, "white")
    label = _FEASIBILITY_LABELS.get(feasibility, feasibility.upper())
    confidence = result.get("confidence", 0)

    _console.print()
    _console.print(
        Panel(
            f"[{color}]{label}[/{color}]  "
            f"[dim](confidence: {confidence:.0%})[/dim]",
            title="[bold]Upwork Analysis Result[/bold]",
            border_style=color.split()[-1],
        )
    )

    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    table.add_column("Field", style="dim", width=22)
    table.add_column("Value")

    table.add_row("Reasoning", result.get("reasoning", "—"))
    table.add_row("Est. hours", str(result.get("estimated_hours", "?")))
    skills = result.get("required_skills", [])
    table.add_row("Required skills", ", ".join(skills) if skills else "—")
    blockers = result.get("blockers", [])
    if blockers:
        table.add_row("[red]Blockers[/red]", "\n".join(f"• {b}" for b in blockers))
    table.add_row("Recommendation", f"[italic]{result.get('recommendation', '—')}[/italic]")

    _console.print(table)


def analyze_upwork(
    url: str | None = None,
    text: str | None = None,
    client=None,
    caveman: bool = False,
    show_tokens: bool = True,
) -> dict:
    from src.token_counter import estimate_upwork_tokens, build_report

    if not url and not text:
        raise ValueError("Provide either --url or --text")

    if url:
        _console.print(f"[dim]Fetching job from:[/dim] {url}")
        job_text = _fetch_upwork_text(url)
    else:
        job_text = text

    _console.print(f"[dim]Job text length:[/dim] {len(job_text)} chars\n")

    if show_tokens:
        est = estimate_upwork_tokens(job_text)
        build_report(est["input"], est["output"], client.model, task_label="Upwork Analysis")

    messages = [
        {"role": "system", "content": _SYSTEM},
        {"role": "user", "content": f"Job posting:\n\n{job_text}"},
    ]

    _console.print("[bold yellow]Analyzing...[/bold yellow]\n")
    raw = client.chat(messages, caveman=caveman, silent=True)

    try:
        result = _extract_json(raw)
    except json.JSONDecodeError as e:
        _console.print(f"[red]Failed to parse analysis JSON: {e}[/red]")
        _console.print("[dim]Raw:[/dim]", raw[:500])
        raise

    _print_result(result, job_text[:200])
    return result

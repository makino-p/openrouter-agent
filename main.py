#!/usr/bin/env python3
"""OpenRouter Agent CLI — project generator, Upwork analyzer, token counter."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import click
from rich.console import Console

load_dotenv()

_console = Console()


def _get_client(model: str | None, caveman: bool) -> "OpenRouterClient":  # noqa: F821
    from src.client import OpenRouterClient

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        _console.print(
            "[red]Error:[/red] OPENROUTER_API_KEY not set. "
            "Copy .env.example to .env and add your key."
        )
        sys.exit(1)

    from config import DEFAULT_MODEL

    return OpenRouterClient(api_key=api_key, model=model or DEFAULT_MODEL)


@click.group()
@click.option("--caveman", is_flag=True, default=False, help="Enable caveman mode (token-efficient compressed output)")
@click.option("--model", "-m", default=None, help="Override OpenRouter model (e.g. openai/gpt-4o)")
@click.option("--no-token-report", is_flag=True, default=False, help="Skip token/cost estimation report")
@click.pass_context
def cli(ctx, caveman, model, no_token_report):
    """OpenRouter Agent — AI-powered project generator and Upwork analyzer."""
    ctx.ensure_object(dict)
    ctx.obj["caveman"] = caveman
    ctx.obj["model"] = model
    ctx.obj["show_tokens"] = not no_token_report

    if caveman:
        _console.print("[dim italic]Caveman mode ON — compressed output for token economy[/dim italic]\n")


@cli.command()
@click.argument("task")
@click.pass_context
def generate(ctx, task: str):
    """Generate a full project from a TASK description.

    \b
    Example:
      agent generate "Build a REST API with FastAPI and PostgreSQL for a todo app"
    """
    client = _get_client(ctx.obj["model"], ctx.obj["caveman"])
    from src.project_gen import generate_project

    generate_project(
        task=task,
        client=client,
        caveman=ctx.obj["caveman"],
        show_tokens=ctx.obj["show_tokens"],
        model=ctx.obj["model"],
    )


@cli.command(name="analyze-upwork")
@click.option("--url", "-u", default=None, help="Upwork job posting URL")
@click.option("--text", "-t", default=None, help="Paste job description text directly")
@click.pass_context
def analyze_upwork(ctx, url: str | None, text: str | None):
    """Analyze an Upwork job offer for AI project feasibility.

    \b
    Examples:
      agent analyze-upwork --url "https://www.upwork.com/jobs/~..."
      agent analyze-upwork --text "Looking for Python developer to build..."
    """
    if not url and not text:
        _console.print("[red]Error:[/red] Provide --url or --text")
        sys.exit(1)

    client = _get_client(ctx.obj["model"], ctx.obj["caveman"])
    from src.upwork import analyze_upwork as _analyze

    _analyze(
        url=url,
        text=text,
        client=client,
        caveman=ctx.obj["caveman"],
        show_tokens=ctx.obj["show_tokens"],
    )


@cli.command()
@click.option("--url", "-u", default=None, help="Upwork job posting URL")
@click.option("--text", "-t", default=None, help="Paste job description text directly")
@click.option("--profile", "-p", default=None, help="Your skills/background to highlight in the proposal")
@click.option("--rate", "-r", default=None, help="Your preferred rate (e.g. '$35/hr' or '$500 fixed')")
@click.pass_context
def proposal(ctx, url: str | None, text: str | None, profile: str | None, rate: str | None):
    """Write a Proposal Cover Letter for an Upwork job.

    \b
    Examples:
      agent proposal --url "https://www.upwork.com/jobs/~..."
      agent proposal --text "Need Python developer to build scraper..."
      agent proposal --text "..." --profile "5 years Python, FastAPI, PostgreSQL" --rate "$40/hr"
      agent --caveman proposal --text "..."
    """
    if not url and not text:
        _console.print("[red]Error:[/red] Provide --url or --text")
        sys.exit(1)

    client = _get_client(ctx.obj["model"], ctx.obj["caveman"])
    from src.proposal import generate_proposal

    generate_proposal(
        url=url,
        text=text,
        profile=profile,
        rate=rate,
        client=client,
        caveman=ctx.obj["caveman"],
        show_tokens=ctx.obj["show_tokens"],
    )


@cli.command()
@click.argument("task")
@click.pass_context
def count(ctx, task: str):
    """Count tokens and estimate cost/time for a TASK without running it.

    \b
    Example:
      agent count "Build a React dashboard with authentication"
      agent count "Build a FastAPI CRUD API" --model openai/gpt-4o-mini
    """
    from src.token_counter import estimate_project_tokens, build_report
    from config import DEFAULT_MODEL

    model = ctx.obj["model"] or DEFAULT_MODEL
    est = estimate_project_tokens(task)
    build_report(est["input"], est["output"], model, task_label=task[:60])


@cli.command()
def models():
    """List available models with pricing."""
    from config import MODEL_PRICING, DEFAULT_MODEL
    from rich.table import Table
    from rich import box

    table = Table(title="Available Models", box=box.ROUNDED, header_style="bold magenta")
    table.add_column("Model", style="cyan")
    table.add_column("Input ($/1M tok)", justify="right")
    table.add_column("Output ($/1M tok)", justify="right")
    table.add_column("~Speed (tok/s)", justify="right")
    table.add_column("Default", justify="center")

    for name, pricing in MODEL_PRICING.items():
        is_default = "✓" if name == DEFAULT_MODEL else ""
        table.add_row(
            name,
            f"${pricing['input']:.2f}",
            f"${pricing['output']:.2f}",
            str(pricing["tps"]),
            f"[green]{is_default}[/green]" if is_default else "",
        )

    _console.print()
    _console.print(table)
    _console.print(
        "\n[dim]Override with: --model <name>  or  OPENROUTER_MODEL=<name> in .env[/dim]\n"
    )


if __name__ == "__main__":
    cli()

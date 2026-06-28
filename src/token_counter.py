"""Token counting, cost estimation, and time reporting."""

import math
import tiktoken
from rich.table import Table
from rich.console import Console
from rich import box

from config import MODEL_PRICING, DEFAULT_MODEL, OUTPUT_TOKEN_MULTIPLIER

_enc = tiktoken.get_encoding("cl100k_base")
_console = Console()


def count_tokens(text: str) -> int:
    return len(_enc.encode(text))


def estimate_project_tokens(task_text: str, system_prompt: str = "") -> dict:
    """Estimate tokens for a full project generation task."""
    input_tokens = count_tokens(task_text) + count_tokens(system_prompt)
    # Each file generation = ~200 tok input overhead + file content output
    # Heuristic: ~6 files average, each ~150 lines at ~4 tok/line = ~3600 tok output
    # Plus planning pass output (~500 tok)
    estimated_output = int(
        max(input_tokens * OUTPUT_TOKEN_MULTIPLIER, 2000)
    )
    return {"input": input_tokens, "output": estimated_output}


def estimate_upwork_tokens(job_text: str) -> dict:
    """Estimate tokens for an Upwork analysis."""
    input_tokens = count_tokens(job_text) + 300  # system prompt overhead
    output_tokens = 350  # JSON response is compact
    return {"input": input_tokens, "output": output_tokens}


def build_report(
    input_tokens: int,
    output_tokens: int,
    model: str = DEFAULT_MODEL,
    task_label: str = "Task",
) -> None:
    """Print a rich token/cost/time report to the console."""
    pricing = MODEL_PRICING.get(model, {"input": 5.0, "output": 15.0, "tps": 60})
    input_cost = (input_tokens / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    total_cost = input_cost + output_cost
    total_tokens = input_tokens + output_tokens

    tps = pricing["tps"]
    estimated_seconds = output_tokens / tps
    minutes = int(estimated_seconds // 60)
    seconds = int(estimated_seconds % 60)
    time_str = f"{minutes}m {seconds}s" if minutes else f"{seconds}s"

    table = Table(
        title=f"[bold cyan]Token Report — {task_label}[/bold cyan]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("Metric", style="dim", width=28)
    table.add_column("Value", justify="right")

    table.add_row("Model", model)
    table.add_row("Input tokens", f"{input_tokens:,}")
    table.add_row("Estimated output tokens", f"{output_tokens:,}")
    table.add_row("Total tokens", f"[bold]{total_tokens:,}[/bold]")
    table.add_row("─" * 28, "─" * 12)
    table.add_row("Input cost", f"${input_cost:.4f}")
    table.add_row("Output cost", f"${output_cost:.4f}")
    table.add_row("Total cost (USD)", f"[bold green]${total_cost:.4f}[/bold green]")
    table.add_row("─" * 28, "─" * 12)
    table.add_row("Token rate", f"~{tps} tok/s")
    table.add_row("Estimated generation time", f"[bold yellow]{time_str}[/bold yellow]")

    _console.print()
    _console.print(table)
    _console.print()

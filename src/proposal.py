"""Upwork Proposal Cover Letter generator."""

import re
import json
import httpx
from bs4 import BeautifulSoup
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from config import SCRAPE_HEADERS

_console = Console()

_SYSTEM = """You are an expert Upwork freelancer with 7+ years of Python development experience and a 100% Job Success Score. You write winning proposal cover letters that get responses.

Rules for your cover letters:
- NEVER start with "Hello", "Hi", "Dear", "I saw your job posting" — start with a hook that shows you understand their SPECIFIC problem
- First sentence: reference the exact technical challenge or outcome they need
- Show you've done this exact type of work before (be specific, not generic)
- Keep it 180-240 words — clients skim; respect their time
- No bullet points — natural, confident prose
- End with ONE smart question that shows deeper thinking about their project
- Suggest a realistic timeline and approach in 1-2 sentences
- Match the client's tone: technical job = technical tone, vague job = clarifying tone

Return a JSON object (raw, no markdown fences):
{
  "cover_letter": "full text of the cover letter",
  "suggested_bid": "e.g. $500 fixed or $35/hr",
  "bid_reasoning": "1 sentence why this rate",
  "smart_questions": ["question 1 to ask client", "question 2 to ask client"],
  "key_hooks": ["what angle you used in the opener", "..."]
}"""


def _fetch_job_text(url: str) -> str:
    try:
        r = httpx.get(url, headers=SCRAPE_HEADERS, timeout=15, follow_redirects=True)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
            tag.decompose()
        for sel in ["[data-test='Description']", ".job-description", "article", "main"]:
            el = soup.select_one(sel)
            if el:
                return el.get_text(separator="\n", strip=True)[:8000]
        return soup.get_text(separator="\n", strip=True)[:8000]
    except httpx.HTTPError as e:
        _console.print(f"[yellow]Warning: Could not fetch URL ({e})[/yellow]")
        return url


def _extract_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r"^```[a-z]*\n?", "", text)
    text = re.sub(r"\n?```$", "", text)
    return json.loads(text.strip())


def _print_proposal(result: dict) -> None:
    _console.print()
    _console.print(
        Panel(
            result["cover_letter"],
            title="[bold green]Upwork Cover Letter[/bold green]",
            border_style="green",
            padding=(1, 2),
        )
    )

    meta = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    meta.add_column("Field", style="dim", width=20)
    meta.add_column("Value")

    meta.add_row("[bold]Suggested bid[/bold]", f"[bold cyan]{result.get('suggested_bid', '—')}[/bold cyan]")
    meta.add_row("Bid reasoning", result.get("bid_reasoning", "—"))

    hooks = result.get("key_hooks", [])
    if hooks:
        meta.add_row("Hook used", "\n".join(f"• {h}" for h in hooks))

    questions = result.get("smart_questions", [])
    if questions:
        meta.add_row(
            "[bold yellow]Questions to ask[/bold yellow]",
            "\n".join(f"[yellow]{i+1}.[/yellow] {q}" for i, q in enumerate(questions)),
        )

    _console.print(meta)
    _console.print()


def generate_proposal(
    url: str | None = None,
    text: str | None = None,
    profile: str | None = None,
    rate: str | None = None,
    client=None,
    caveman: bool = False,
    show_tokens: bool = True,
) -> dict:
    from src.token_counter import count_tokens, build_report

    if not url and not text:
        raise ValueError("Provide --url or --text")

    if url:
        _console.print(f"[dim]Fetching job from:[/dim] {url}")
        job_text = _fetch_job_text(url)
    else:
        job_text = text

    _console.print(f"[dim]Job text length:[/dim] {len(job_text)} chars\n")

    user_content = f"Job posting:\n\n{job_text}"
    if profile:
        user_content += f"\n\nMy background/skills to highlight:\n{profile}"
    if rate:
        user_content += f"\n\nPreferred rate: {rate}"

    if show_tokens:
        input_tok = count_tokens(_SYSTEM) + count_tokens(user_content)
        output_tok = 600  # cover letter JSON is ~600 tokens
        build_report(input_tok, output_tok, client.model, task_label="Proposal Generation")

    messages = [
        {"role": "system", "content": _SYSTEM},
        {"role": "user", "content": user_content},
    ]

    _console.print("[bold yellow]Writing proposal...[/bold yellow]\n")
    raw = client.chat(messages, caveman=caveman, silent=True)

    try:
        result = _extract_json(raw)
    except json.JSONDecodeError as e:
        _console.print(f"[red]Failed to parse proposal JSON: {e}[/red]")
        _console.print("[dim]Raw:[/dim]", raw[:600])
        raise

    _print_proposal(result)
    return result

"""Model pricing and default settings for OpenRouter agent."""

# Prices in USD per 1M tokens (verified against OpenRouter API 2026-06)
MODEL_PRICING: dict[str, dict] = {
    # Qwen3 Coder family
    "qwen/qwen3-coder": {"input": 0.22, "output": 1.80, "tps": 80},
    "qwen/qwen3-coder-next": {"input": 0.11, "output": 0.80, "tps": 90},
    "qwen/qwen3-coder-plus": {"input": 0.65, "output": 3.25, "tps": 60},
    "qwen/qwen3-coder-flash": {"input": 0.195, "output": 0.975, "tps": 100},
    "qwen/qwen3-coder:free": {"input": 0.0, "output": 0.0, "tps": 40},
    # Anthropic Claude
    "anthropic/claude-sonnet-4.6": {"input": 3.0, "output": 15.0, "tps": 80},
    "~anthropic/claude-sonnet-latest": {"input": 3.0, "output": 15.0, "tps": 80},
    "anthropic/claude-haiku-4.5": {"input": 1.0, "output": 5.0, "tps": 100},
    "anthropic/claude-opus-4.8": {"input": 5.0, "output": 25.0, "tps": 50},
    # OpenAI
    "openai/gpt-4o": {"input": 2.5, "output": 10.0, "tps": 70},
    "openai/gpt-4o-mini": {"input": 0.15, "output": 0.6, "tps": 100},
    # Google Gemini
    "google/gemini-2.5-pro": {"input": 1.25, "output": 10.0, "tps": 70},
    "google/gemini-2.5-flash": {"input": 0.30, "output": 2.5, "tps": 100},
    "google/gemini-3.5-flash": {"input": 1.5, "output": 9.0, "tps": 100},
    # Meta Llama
    "meta-llama/llama-3.3-70b-instruct": {"input": 0.10, "output": 0.32, "tps": 90},
    "meta-llama/llama-3.3-70b-instruct:free": {"input": 0.0, "output": 0.0, "tps": 40},
    "meta-llama/llama-3.1-8b-instruct": {"input": 0.02, "output": 0.03, "tps": 120},
    # Qwen3 general
    "qwen/qwen3-235b-a22b": {"input": 0.455, "output": 1.82, "tps": 50},
    "qwen/qwen3-32b": {"input": 0.08, "output": 0.28, "tps": 90},
    "qwen/qwen3-14b": {"input": 0.10, "output": 0.24, "tps": 100},
}

DEFAULT_MODEL = "qwen/qwen3-coder"
OUTPUT_DIR = "output"

# Heuristic: generated project output is ~3x the task description tokens
OUTPUT_TOKEN_MULTIPLIER = 3.0

# Upwork scrape headers
SCRAPE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

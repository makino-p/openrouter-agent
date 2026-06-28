# OpenRouter Agent

AI-powered CLI agent for automatic project generation, Upwork offer analysis, and proposal writing. Powered by [OpenRouter](https://openrouter.ai) — works with any LLM (Qwen3, Claude, GPT-4o, Gemini, Llama, and 330+ more).

---

## Features

| Command | What it does |
|---|---|
| `generate` | Takes a task description → creates a complete project with all files and directories |
| `analyze-upwork` | Analyzes an Upwork job offer → classifies if an AI agent can fully build it |
| `proposal` | Writes a professional Upwork Cover Letter tailored to the job |
| `count` | Counts tokens and estimates cost + generation time before spending anything |
| `models` | Lists all available models with pricing |
| `--caveman` | Global flag — compresses all LLM output for maximum token economy |

---

## Installation

**Requirements:** Python 3.10+, [uv](https://github.com/astral-sh/uv) (recommended) or pip

```bash
git clone https://github.com/YOUR_USERNAME/openrouter-agent.git
cd openrouter-agent

# Create virtual environment and install dependencies
~/.local/bin/uv venv .venv
~/.local/bin/uv pip install -r requirements.txt

# Or with pip
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Configuration

```bash
cp .env.example .env
```

Edit `.env`:
```env
OPENROUTER_API_KEY=sk-or-v1-your-key-here
OPENROUTER_MODEL=qwen/qwen3-coder
```

Get your API key at [openrouter.ai/keys](https://openrouter.ai/keys).

---

## Usage

All commands run via the `./agent` wrapper script (no need to activate venv manually).

### 1. Generate a Full Project

Takes any task description and creates a complete, runnable project with all files.

```bash
./agent generate "Build a REST API with FastAPI and PostgreSQL for a todo app"
./agent generate "Build a Telegram bot that tracks crypto prices"
./agent generate "Create a web scraper for product prices with CSV export"
```

Output is saved to `./output/<project-name>/`.

**With a specific model:**
```bash
./agent --model openai/gpt-4o generate "Build a CLI password manager in Python"
```

---

### 2. Analyze an Upwork Job Offer

Evaluates whether an AI agent can fully deliver the project. Returns feasibility rating, blockers, required skills, and time estimate.

```bash
# Paste job description directly
./agent analyze-upwork --text "Need Python developer to build a web scraper..."

# From a URL (public Upwork listings)
./agent analyze-upwork --url "https://www.upwork.com/jobs/~..."
```

**Feasibility ratings:**
- `FULLY AUTOMATABLE` — agent can build the complete project
- `PARTIALLY AUTOMATABLE` — most of it is automatable, some parts need human input
- `NOT FEASIBLE` — requires domain expertise, proprietary systems, or creative direction

---

### 3. Write a Proposal Cover Letter

Generates a professional, non-template Upwork cover letter tailored to the specific job. Includes suggested bid, hook analysis, and smart questions to ask the client.

```bash
# Basic usage
./agent proposal --text "Need Python developer for bug fixes in SaaS scripts and APIs"

# With your profile and rate
./agent proposal \
  --text "Job description here..." \
  --profile "5 years Python, FastAPI, PostgreSQL, Docker" \
  --rate "\$40/hr"

# From URL
./agent proposal --url "https://www.upwork.com/jobs/~..."
```

The generated letter:
- Starts with a hook (never "Hello, I saw your posting...")
- References the client's specific technical problem
- 180–240 words — concise and scannable
- Ends with a smart question that shows expertise
- Includes a suggested bid with reasoning

---

### 4. Count Tokens & Estimate Cost

Preview token usage, cost in USD, and generation time before running any paid command.

```bash
./agent count "Build a React dashboard with authentication and real-time data"

# With a specific model
./agent count "Build a Django REST API" --model openai/gpt-4o-mini
```

---

### 5. List Models & Pricing

```bash
./agent models
```

Shows all configured models with input/output pricing per 1M tokens and estimated generation speed.

---

## Caveman Mode

Global flag `--caveman` compresses all LLM output for maximum token efficiency (~60–75% shorter responses). Useful when you want fast, no-fluff results.

```bash
./agent --caveman generate "Build a CLI calculator in Python"
./agent --caveman proposal --text "Job description..."
./agent --caveman analyze-upwork --text "Job description..."
```

---

## Skip Token Report

Add `--no-token-report` to skip the cost estimation table:

```bash
./agent --no-token-report generate "Build a FastAPI app"
./agent --caveman --no-token-report proposal --text "..."
```

---

## Model Selection

Override the default model for any command:

```bash
# Cheapest (free tier)
./agent --model qwen/qwen3-coder:free generate "..."

# Most powerful Qwen coder
./agent --model qwen/qwen3-coder-plus generate "..."

# OpenAI
./agent --model openai/gpt-4o proposal --text "..."

# Claude
./agent --model anthropic/claude-sonnet-4.6 generate "..."
```

See `./agent models` for full list with pricing.

---

## Project Structure

```
openrouter-agent/
├── agent                  # Executable wrapper script
├── main.py                # CLI entry point (click)
├── config.py              # Model pricing table, default settings
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
└── src/
    ├── client.py          # OpenRouter API client (openai SDK)
    ├── token_counter.py   # Token counting + cost/time estimation
    ├── caveman.py         # Caveman mode system prompt
    ├── project_gen.py     # Project generator (2-pass: plan → files)
    ├── upwork.py          # Upwork offer analyzer
    └── proposal.py        # Cover letter generator
```

---

## Supported Models (pre-configured)

| Model | Input $/1M | Output $/1M | Best for |
|---|---|---|---|
| `qwen/qwen3-coder` *(default)* | $0.22 | $1.80 | Code generation |
| `qwen/qwen3-coder-next` | $0.11 | $0.80 | Fast code tasks |
| `qwen/qwen3-coder:free` | FREE | FREE | Testing |
| `anthropic/claude-sonnet-4.6` | $3.00 | $15.00 | Complex reasoning |
| `openai/gpt-4o` | $2.50 | $10.00 | General purpose |
| `openai/gpt-4o-mini` | $0.15 | $0.60 | Simple tasks |
| `google/gemini-2.5-flash` | $0.30 | $2.50 | Long context |
| `meta-llama/llama-3.3-70b-instruct:free` | FREE | FREE | Free tier |

Run `./agent models` for full list.

---

## Requirements

```
openai>=1.30.0
tiktoken>=0.7.0
click>=8.1.0
rich>=13.7.0
httpx>=0.27.0
beautifulsoup4>=4.12.0
python-dotenv>=1.0.0
pydantic>=2.7.0
```

---

## License

MIT

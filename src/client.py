"""OpenRouter API client wrapping the openai SDK."""

import os
import sys
import tiktoken
from openai import OpenAI

from src.caveman import caveman_wrap

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
_enc = tiktoken.get_encoding("cl100k_base")


class OpenRouterClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.environ["OPENROUTER_API_KEY"]
        self.model = model or os.environ.get("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
        self._client = OpenAI(
            api_key=self.api_key,
            base_url=OPENROUTER_BASE_URL,
            default_headers={
                "HTTP-Referer": "https://github.com/openrouter-agent",
                "X-Title": "OpenRouter Agent",
            },
        )

    def chat(
        self,
        messages: list[dict],
        stream: bool = True,
        caveman: bool = False,
        silent: bool = False,
        **kwargs,
    ) -> str:
        if caveman:
            messages = caveman_wrap(messages)

        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=stream,
            **kwargs,
        )

        if stream:
            content = ""
            for chunk in response:
                delta = chunk.choices[0].delta.content or ""
                content += delta
                if not silent:
                    print(delta, end="", flush=True)
            if not silent:
                print()
            return content
        else:
            return response.choices[0].message.content or ""

    def count_tokens(self, text: str) -> int:
        return len(_enc.encode(text))

    def count_messages_tokens(self, messages: list[dict]) -> int:
        total = sum(self.count_tokens(m.get("content", "")) + 4 for m in messages)
        return total + 2

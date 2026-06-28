"""Caveman mode — ultra-compressed LLM output for token economy."""

CAVEMAN_SYSTEM_PROMPT = """CAVEMAN MODE. Rules:
- No fluff. No pleasantries. No "certainly/sure/great".
- Max density per token. Lists > paragraphs.
- Abbreviate: func=function, var=variable, impl=implementation, req=requirement, cfg=config, dir=directory, dep=dependency, param=parameter, ret=return, msg=message, err=error, attr=attribute, obj=object, str=string, int=integer, bool=boolean, dict=dictionary, lst=list.
- Code over explanation. No obvious comments.
- Short sentences only. Skip filler words.
- Skip conclusions/summaries unless new info.
- JSON output: minified, no trailing commas."""


def caveman_wrap(messages: list[dict]) -> list[dict]:
    """Inject caveman system prompt as the first system message."""
    first = messages[0] if messages else {}
    if first.get("role") == "system":
        messages = [
            {"role": "system", "content": CAVEMAN_SYSTEM_PROMPT + "\n\n" + first["content"]},
            *messages[1:],
        ]
    else:
        messages = [{"role": "system", "content": CAVEMAN_SYSTEM_PROMPT}, *messages]
    return messages

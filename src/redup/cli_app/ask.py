"""Local natural-language previews for deterministic duplication analysis."""

from __future__ import annotations

import shlex
import unicodedata


_PROFILES = {
    "scan": (("znajdź duplikaty w", "pokaż duplikaty w"),
             ("find duplicates in", "scan duplicates in"),
             ("--format", "json", "--no-semantic")),
    "tasks": (("zaplanuj refaktoryzację w", "pokaż plan refaktoryzacji w"),
              ("plan refactoring in", "show refactoring plan in"), ("--dry-run",)),
}


def _fold(text: str) -> str:
    plain = unicodedata.normalize("NFD", text.casefold().replace("ł", "l"))
    return "".join(ch for ch in plain if not unicodedata.combining(ch))


def registry() -> dict:
    endpoints = []
    for action, (pl, en, flags) in _PROFILES.items():
        endpoints.append({
            "id": f"redup.{action}", "service": "redup", "title": action,
            "protocol": "cli", "readOnly": True, "effects": ["read"], "requiresConfirmation": False,
            "cli": {"binary": "redup", "commandTemplate": " ".join(["redup", action, "{path}", *flags])},
            "parameters": [{"name": "path", "type": "string", "location": "arg", "required": True}],
            "nlIntents": [{"lang": lang, "phrases": [f"{phrase} {{path}}" for phrase in phrases]}
                          for lang, phrases in (("pl", pl), ("en", en))],
            "x-apifit-context": [{"name": "min_lines", "flag": "--min-lines", "type": "integer", "required": False}],
        })
    return {"schema": "wellmanifest.api-registry/v1", "version": "1.0.0",
            "services": [{"id": "redup", "name": "reDUP", "protocol": "cli"}], "endpoints": endpoints}


def _native(prompt: str) -> tuple[str, list[str]]:
    if (not isinstance(prompt, str) or not 0 < len(prompt) <= 512 or not prompt.isprintable()
            or any(c in prompt for c in ";&|$`<>\\\"")):
        raise ValueError("expected one bounded duplicate analysis query")
    words = prompt.strip().removesuffix("?").split()
    if words and _fold(words[0]) in ("prosze", "please"):
        words = words[1:]
    for action, (pl, en, flags) in _PROFILES.items():
        for prefix in (*pl, *en):
            count = len(prefix.split())
            if len(words) > count and _fold(" ".join(words[:count])) == _fold(prefix):
                path = " ".join(words[count:])
                if path.startswith(("-", "@")) or len(path) > 256 or any(word.startswith("--") for word in words[count:]):
                    raise ValueError("expected one project path")
                return action, ["redup", action, path, *flags]
    raise ValueError("unknown reDUP intent")


def _apifit():
    try:
        from apifit.ask import ask
    except ModuleNotFoundError as exc:
        if exc.name not in ("apifit", "apifit.ask"):
            raise
        return None, None
    try:
        from apifit.context import ask_context
    except ModuleNotFoundError as exc:
        if exc.name != "apifit.context":
            raise
        ask_context = None
    return ask, ask_context


def preview(prompt: str, *, min_lines: int | None = None) -> dict:
    action, base = _native(prompt)
    if min_lines is not None and (type(min_lines) is not int or min_lines < 1 or len(str(min_lines)) > 18):
        raise ValueError("min_lines must be a positive integer")
    context = {} if min_lines is None else {"min_lines": min_lines}
    argv = base if min_lines is None else [*base, "--min-lines", str(min_lines)]
    ask, ask_context = _apifit()
    source = "native"
    if ask is not None:
        result = ask_context(prompt, registry(), context) if ask_context is not None else ask(prompt, registry())
        expected = argv if ask_context is not None else base
        if (not isinstance(result, dict) or result.get("schema") != "apifit/ask/v1"
                or result.get("executed") is not False or result.get("operation") != f"redup.{action}"
                or result.get("argv") != expected):
            raise ValueError("conflicting ApiFit command")
        source = "apifit-context" if ask_context is not None else "apifit"
    return {"schema": "redup.ask/v1", "source": source, "operation": f"redup.{action}",
            "argv": argv, "shell": shlex.join(argv), "executed": False}

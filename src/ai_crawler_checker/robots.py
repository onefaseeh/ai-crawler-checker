"""A small robots.txt matcher that follows RFC 9309 (the rules Google uses).

- Groups are picked by exact product token, case-insensitive. If no group
  names the crawler, the "*" group applies.
- Groups that name the same crawler are merged.
- The longest matching rule wins. On a tie, Allow wins.
- "*" matches any run of characters and "$" anchors the end of the path.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Group:
    agents: list[str] = field(default_factory=list)
    rules: list[tuple[bool, str]] = field(default_factory=list)  # (allow, pattern)


def parse(text: str) -> list[Group]:
    groups: list[Group] = []
    current: Group | None = None
    last_was_agent = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if current is None or not last_was_agent:
                current = Group()
                groups.append(current)
            current.agents.append(value.lower())
            last_was_agent = True
        elif key in ("allow", "disallow"):
            last_was_agent = False
            if current is None:
                continue
            if key == "disallow" and value == "":
                continue  # an empty Disallow allows everything
            current.rules.append((key == "allow", value))
        else:
            # Sitemap and unknown lines do not end a run of user-agent lines in
            # practice, but rules after them still belong to the same group.
            pass
    return groups


def _pattern_to_regex(pattern: str) -> re.Pattern[str]:
    anchored = pattern.endswith("$")
    if anchored:
        pattern = pattern[:-1]
    body = ".*".join(re.escape(part) for part in pattern.split("*"))
    return re.compile(body + ("$" if anchored else ""))


def rules_for(groups: list[Group], token: str) -> tuple[list[tuple[bool, str]], str]:
    """Return the rules that apply to a crawler, and which group they came from."""
    token = token.lower()
    named = [g for g in groups if token in g.agents]
    if named:
        return [r for g in named for r in g.rules], token
    star = [g for g in groups if "*" in g.agents]
    if star:
        return [r for g in star for r in g.rules], "*"
    return [], "none"


def is_allowed(rules: list[tuple[bool, str]], path: str) -> bool:
    if path in ("/robots.txt",):
        return True
    best_len, best_allow = -1, True
    for allow, pattern in rules:
        if not pattern:
            continue
        if _pattern_to_regex(pattern).match(path):
            length = len(pattern)
            if length > best_len or (length == best_len and allow):
                best_len, best_allow = length, allow
    return best_allow

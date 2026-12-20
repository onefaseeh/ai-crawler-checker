from ai_crawler_checker.robots import is_allowed, parse, rules_for

TXT = """
User-agent: *
Disallow: /private/

User-agent: GPTBot
User-agent: CCBot
Disallow: /

User-agent: OAI-SearchBot
Allow: /
Disallow: /drafts/
Allow: /drafts/public$

User-agent: Googlebot
Disallow: /*.pdf$
"""


def check(token, path):
    rules, _ = rules_for(parse(TXT), token)
    return is_allowed(rules, path)


def test_named_group_blocks():
    assert not check("GPTBot", "/")
    assert not check("ccbot", "/blog/")


def test_falls_back_to_star():
    assert check("ClaudeBot", "/blog/")
    assert not check("ClaudeBot", "/private/x")


def test_longest_match_and_anchor():
    assert check("OAI-SearchBot", "/blog/")
    assert not check("OAI-SearchBot", "/drafts/a")
    assert check("OAI-SearchBot", "/drafts/public")
    assert not check("OAI-SearchBot", "/drafts/public2")


def test_wildcard():
    assert not check("Googlebot", "/files/a.pdf")
    assert check("Googlebot", "/files/a.pdf?x=1")


def test_named_group_does_not_inherit_star():
    assert check("Googlebot", "/private/x")


def test_empty_file_allows():
    rules, group = rules_for(parse(""), "GPTBot")
    assert group == "none" and is_allowed(rules, "/")

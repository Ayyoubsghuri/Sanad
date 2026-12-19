"""Replies of OpenAI-compatible models (local Ollama / LM Studio, Gemini, Groq...) are read tolerantly."""
import pytest

from legalrag.llm.providers import GenRequest, OpenAICompatProvider, parse_json_reply
from legalrag.privacy.gateway import CloudUnavailable


def reply(content, finish="stop"):
    return {"choices": [{"message": {"content": content}, "finish_reason": finish}]}


def test_thinking_fences_and_text_around_the_json_are_read():
    assert parse_json_reply(reply('{"a": 1}')) == {"a": 1}
    assert parse_json_reply(reply('<think>\nLet me check the articles…\n</think>\n{"a": 2}')) == {"a": 2}
    assert parse_json_reply(reply('```json\n{"a": 3}\n```')) == {"a": 3}
    assert parse_json_reply(reply('Here is the answer:\n{"a": 4, "b": "{x}"}\nHope it helps.')) == {"a": 4, "b": "{x}"}
    assert parse_json_reply(reply([{"type": "text", "text": '{"a": 5}'}])) == {"a": 5}


def test_empty_cut_or_plain_text_replies_say_why():
    with pytest.raises(ValueError, match="ran out of room"):
        parse_json_reply(reply("", "length"))
    with pytest.raises(ValueError, match="ran out of room"):
        parse_json_reply(reply("<think>still thinking about article 41 and", "length"))
    with pytest.raises(ValueError, match="plain text"):
        parse_json_reply(reply("I cannot answer that."))
    with pytest.raises(ValueError, match="cut"):
        parse_json_reply(reply('{"claims": [{"text": "abc', "length"))


class FakeGateway:
    def __init__(self, replies):
        self.replies, self.bodies = list(replies), []

    def post_json(self, **kw):
        self.bodies.append(kw["body"])
        r = self.replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def _req():
    return GenRequest("system", {"q": 1}, {"type": "object"}, [], None)


def test_a_server_that_ignores_the_schema_gets_one_retry_in_json_mode():
    g = FakeGateway([reply("Sure! The answer is that the trial period is 3 months."), reply('{"ok": true}')])
    out = OpenAICompatProvider(g, "qwen2.5:7b", lambda: None, "http://127.0.0.1:11434/v1").generate_json(_req())
    assert out == {"ok": True}
    assert g.bodies[0]["response_format"]["type"] == "json_schema" and g.bodies[0]["max_tokens"] == 3000
    assert g.bodies[1]["response_format"] == {"type": "json_object"} and "JSON schema" in g.bodies[1]["messages"][0]["content"]


def test_json_mode_refused_keeps_the_first_reason_and_max_tokens_is_renamed_when_refused():
    g = FakeGateway([reply(""), CloudUnavailable("400 response_format json_object not supported")])
    with pytest.raises(ValueError, match="empty reply"):
        OpenAICompatProvider(g, "m", lambda: None, "https://api.example.com/v1").generate_json(_req())
    g = FakeGateway([CloudUnavailable("400 Unsupported parameter: 'max_tokens'"), reply('{"ok": 1}')])
    assert OpenAICompatProvider(g, "m2", lambda: "k", "https://api.example.com/v1").generate_json(_req()) == {"ok": 1}
    assert "max_completion_tokens" in g.bodies[1] and "max_tokens" not in g.bodies[1]

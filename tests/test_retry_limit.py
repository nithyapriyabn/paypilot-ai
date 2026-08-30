"""Fix 5 - the agent retry loop must be bounded."""

import asyncio

import pytest

from agent.backend import main as backend_main
from agent.backend.types.types import AgentCallResponse, FunctionPayload


@pytest.fixture
def call_counter(monkeypatch):
    """Replace `call_agent` with a counting stub returning queued responses."""

    calls: list[str] = []

    def install(responses: list[AgentCallResponse]):
        queue = list(responses)

        async def fake_call_agent(req):
            calls.append(req.question)
            # Repeat the last queued response once the queue is exhausted.
            return queue.pop(0) if len(queue) > 1 else queue[0]

        monkeypatch.setattr(backend_main, "call_agent", fake_call_agent)
        return calls

    return install


def _run(coro):
    return asyncio.run(coro)


def test_successful_first_attempt_calls_agent_once(call_counter):
    calls = call_counter([AgentCallResponse(answer="Here you go")])

    resp = _run(
        backend_main.call_agent_with_retry(
            question="show me bags", session_id="s1", delay_seconds=0
        )
    )

    assert resp.answer == "Here you go"
    assert len(calls) == 1


def test_empty_response_stops_after_max_attempts(call_counter):
    calls = call_counter([AgentCallResponse(answer="")])

    resp = _run(
        backend_main.call_agent_with_retry(
            question="show me bags", session_id="s1", max_attempts=3, delay_seconds=0
        )
    )

    # Bounded: exactly max_attempts calls, then it gives up instead of looping forever.
    assert len(calls) == 3
    assert resp.answer == ""


def test_retry_recovers_when_a_later_attempt_succeeds(call_counter):
    calls = call_counter([
        AgentCallResponse(answer=""),
        AgentCallResponse(answer="Found 3 bags"),
    ])

    resp = _run(
        backend_main.call_agent_with_retry(
            question="show me bags", session_id="s1", max_attempts=3, delay_seconds=0
        )
    )

    assert resp.answer == "Found 3 bags"
    assert len(calls) == 2


def test_function_payloads_alone_count_as_a_valid_response(call_counter):
    calls = call_counter([
        AgentCallResponse(
            answer="",
            function_payloads=[FunctionPayload(name="create_cart_widget", payload={})],
        )
    ])

    resp = _run(
        backend_main.call_agent_with_retry(
            question="show my cart", session_id="s1", delay_seconds=0
        )
    )

    assert len(calls) == 1
    assert resp.function_payloads


def test_max_attempts_is_never_less_than_one(call_counter):
    calls = call_counter([AgentCallResponse(answer="")])

    _run(
        backend_main.call_agent_with_retry(
            question="hi", session_id="s1", max_attempts=0, delay_seconds=0
        )
    )

    assert len(calls) == 1

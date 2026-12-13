"""Unit tests for the --reasoning-effort option."""

import inspect

import pytest
import typer

from minutus import minutus

pytestmark = pytest.mark.unit


def test_chat_accepts_reasoning_effort_for_model_creation():
    """The chat command must expose reasoning_effort and forward it to ChatOpenAI."""
    signature = inspect.signature(minutus.chat)
    assert "reasoning_effort" in signature.parameters
    assert signature.parameters["reasoning_effort"].annotation is str

    source = inspect.getsource(minutus.chat)
    assert "reasoning_effort=reasoning_effort" in source


@pytest.mark.asyncio
async def test_reasoning_effort_value_is_passed_through_unchanged(monkeypatch):
    """Whatever value the user supplies reaches ChatOpenAI without validation."""
    captured = {}

    class FakeChatOpenAI:
        def __init__(self, **kwargs):
            captured.update(kwargs)
            raise RuntimeError("stop before agent creation")

    monkeypatch.setattr(minutus, "ChatOpenAI", FakeChatOpenAI)
    monkeypatch.setenv("MINUTUS_OPENAI_API_KEY", "test-key")

    # Direct Python callers must supply every parameter explicitly: Typer
    # resolves OptionInfo defaults only when invoking through the CLI. The
    # fake's RuntimeError is converted to typer.Exit(1) by cli_error_boundary,
    # which also proves the command reached the model constructor.
    with pytest.raises(typer.Exit):
        await minutus.chat(
            model_name="unused",
            api_key=None,
            api_key_file=None,
            base_url=None,
            files=[],
            image=None,
            system_prompt="",
            prompt="hello",
            prompt_file=None,
            system_prompt_file=None,
            mcp_config_json=None,
            print_tool_names=False,
            auto_run_tools=[],
            auto_run_all_tools=False,
            non_interactive=False,
            temperature=None,
            reasoning_effort="whatever-the-provider-accepts",
            structured_output=None,
            structured_output_strategy=minutus.StructuredOutputStrategy.provider,
            clipboard=False,
            max_input_lines=minutus.DEFAULT_MAX_INPUT_LINES,
            summarization_context_size=None,
            use_shell_command_tool=False,
            shell_command_timeout=30.0,
            use_read_url_tool=False,
            read_only_workspace_tools=False,
            read_write_workspace_tools=False,
            debug=False,
        )

    assert captured.get("reasoning_effort") == "whatever-the-provider-accepts"
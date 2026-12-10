from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import digitalhub_runtime_python.utils.inputs as inputs_module


def test_compose_inputs_raises_the_error_of_an_input_unchanged(monkeypatch) -> None:
    monkeypatch.setattr(inputs_module.entity_factory, "build_entity_from_dict", Mock(side_effect=KeyError("kind")))

    with pytest.raises(KeyError, match="kind"):
        inputs_module.compose_inputs({"data": {}}, {}, True, lambda data: None, "project")


def test_a_run_argument_without_a_run_in_the_context_raises(monkeypatch) -> None:
    monkeypatch.setattr(inputs_module, "get_context", Mock(return_value=SimpleNamespace(run=None)))

    with pytest.raises(RuntimeError, match="^No run in the context of project 'project'.$"):
        inputs_module.compose_inputs({}, {}, True, lambda run: None, "project")

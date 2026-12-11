from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from digitalhub.context.context import Context
from digitalhub.plugins import Relationship, State

import digitalhub_runtime_python.utils.outputs as outputs_module


def test_build_new_status_includes_context_registered_entities(monkeypatch) -> None:
    project = SimpleNamespace(
        name="project",
        _client=Mock(),
        spec=SimpleNamespace(config={}, source="."),
    )
    context = Context(project)
    context.set_run(SimpleNamespace(key="run-key", id="run-id"))
    entity = SimpleNamespace(name="artifact", key="artifact-key", add_relationship=Mock())
    context.register_entity(entity)
    get_context = Mock(return_value=context)
    monkeypatch.setattr(outputs_module, "get_context", get_context)

    status = outputs_module.build_new_status("project", {"result": 42})

    assert status == {
        "state": State.COMPLETED.value,
        "outputs": {"artifact": "artifact-key"},
        "results": {"result": 42},
    }
    entity.add_relationship.assert_called_once_with(Relationship.PRODUCEDBY.value, "run-key:run-id")
    get_context.assert_called_once_with("project")


def test_dicts_lists_and_none_are_results() -> None:
    objects = outputs_module.collect_outputs([{"acc": 0.9}, [1, 2], None], ["d", "l", "n"], "project", "run-key")

    assert objects == {"d": {"acc": 0.9}, "l": [1, 2], "n": None}


def test_an_unsupported_output_raises_without_writing_files(monkeypatch, tmp_path) -> None:
    monkeypatch.chdir(tmp_path)

    with pytest.raises(TypeError, match="Output 'model' of type object"):
        outputs_module.collect_outputs([object()], ["model"], "project", "run-key")

    assert list(tmp_path.iterdir()) == []

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from digitalhub.utils.generic_utils import encode_string

import digitalhub_runtime_python.utils.outputs as outputs_module
from digitalhub_runtime_python.runtimes.runtime import RuntimePythonJob


@pytest.mark.parametrize(
    ("code", "results"),
    [
        ("def f(x):\n    return x * 2\n", {"output_0": 6}),
        ("def f(x):\n    return x, x + 1\n", {"output_0": 3, "output_1": 4}),
    ],
)
def test_a_local_job_names_its_results_without_warnings(monkeypatch, tmp_path, code, results) -> None:
    monkeypatch.setattr(RuntimePythonJob, "_working_dir", Mock(return_value=tmp_path))
    monkeypatch.setattr(RuntimePythonJob, "_validate_task", Mock(return_value="job"))
    monkeypatch.setattr(outputs_module, "get_context", Mock(return_value=SimpleNamespace(logged={})))
    warning = Mock()
    monkeypatch.setattr(outputs_module.logger, "warning", warning)
    spec = SimpleNamespace(source={"base64": encode_string(code), "handler": "f"}, inputs=None, parameters={"x": 3})
    run = SimpleNamespace(spec=spec, project="project", key="run-key", local_execution=lambda: True)

    status = RuntimePythonJob("project").run(run)

    assert status["results"] == results
    warning.assert_not_called()

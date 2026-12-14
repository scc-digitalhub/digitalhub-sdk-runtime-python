from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import digitalhub.stores.session as session_module
import pytest
from digitalhub.stores.session import Session
from digitalhub.utils.generic_utils import encode_string

import digitalhub_runtime_python.utils.outputs as outputs_module
from digitalhub_runtime_python.runtimes.runtime import RuntimePythonJob


@pytest.fixture
def project_root(monkeypatch, tmp_path) -> Path:
    """Give the project a local root in ``tmp_path``, without Core."""
    root = tmp_path / "root"
    root.mkdir()
    session = Session(transport=Mock(), identity=Mock())
    session.project("project").remember({}, str(root))
    monkeypatch.setattr(session_module, "_session", session)
    monkeypatch.setattr(RuntimePythonJob, "_validate_task", Mock(return_value="job"))
    monkeypatch.setattr(outputs_module, "get_context", Mock(return_value=SimpleNamespace(logged={})))
    return root


def _run(code: str, parameters: dict | None = None) -> SimpleNamespace:
    spec = SimpleNamespace(source={"base64": encode_string(code), "handler": "f"}, inputs=None, parameters=parameters)
    return SimpleNamespace(spec=spec, project="project", key="run-key", local_execution=lambda: True)


@pytest.mark.parametrize(
    ("code", "results"),
    [
        ("def f(x):\n    return x * 2\n", {"output_0": 6}),
        ("def f(x):\n    return x, x + 1\n", {"output_0": 3, "output_1": 4}),
    ],
)
def test_a_local_job_names_its_results_without_warnings(monkeypatch, project_root, code, results) -> None:
    warning = Mock()
    monkeypatch.setattr(outputs_module.logger, "warning", warning)

    status = RuntimePythonJob("project").run(_run(code, {"x": 3}))

    assert status["results"] == results
    warning.assert_not_called()
    assert list(project_root.iterdir()) == []


def test_a_local_job_runs_its_source_outside_the_project_root_and_removes_it(project_root) -> None:
    status = RuntimePythonJob("project").run(_run("def f():\n    return __file__\n"))

    source = Path(status["results"]["output_0"])
    assert not source.is_relative_to(project_root)
    assert not source.parent.exists()


def test_a_failing_local_job_removes_its_source(project_root) -> None:
    with pytest.raises(RuntimeError, match="ValueError") as error:
        RuntimePythonJob("project").run(_run("def f():\n    raise ValueError(__file__)\n"))

    source = Path(str(error.value).rsplit(": ", 1)[1])
    assert not source.is_relative_to(project_root)
    assert not source.parent.exists()


def test_a_job_started_inside_a_job_leaves_the_source_of_the_first_in_place(project_root) -> None:
    inner = _run("def f():\n    return 1\n")
    outer = _run(
        "import pathlib\n\ndef f(start):\n    start()\n    return pathlib.Path(__file__).exists()\n",
        {"start": lambda: RuntimePythonJob("project").run(inner)},
    )

    status = RuntimePythonJob("project").run(outer)

    assert status["results"] == {"output_0": True}


def test_a_function_with_the_handler_decorator_names_its_results(project_root) -> None:
    code = (
        "from digitalhub_runtime_python import handler\n\n@handler(outputs=['doubled'])\ndef f(x):\n    return x * 2\n"
    )

    status = RuntimePythonJob("project").run(_run(code, {"x": 3}))

    assert status["results"] == {"doubled": 6}


def test_a_function_with_another_decorator_gets_only_its_arguments(project_root) -> None:
    code = (
        "import functools\n\n"
        "def logged(func):\n"
        "    @functools.wraps(func)\n"
        "    def wrapper(*args, **kwargs):\n"
        "        return func(*args, **kwargs)\n"
        "    return wrapper\n\n"
        "@logged\n"
        "def f(x):\n"
        "    return x * 2\n"
    )

    status = RuntimePythonJob("project").run(_run(code, {"x": 3}))

    assert status["results"] == {"output_0": 6}

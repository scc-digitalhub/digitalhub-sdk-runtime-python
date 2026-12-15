from types import SimpleNamespace
from unittest.mock import Mock

import digitalhub.entities._mixin.source.entity as source_entity_module
import pytest
from digitalhub.factory.entity import entity_factory
from digitalhub.factory.registry import registry
from digitalhub.plugins import BuildRun, EntityIORunMixin, Function, ServeRun, build_spec
from pydantic import ValidationError

from digitalhub_runtime_python.entities._commons.enums import EntityKinds
from digitalhub_runtime_python.entities.function._base.models import PythonSourceCode
from digitalhub_runtime_python.entities.function.guardrail.models import ProcessingMode
from digitalhub_runtime_python.entities.function.guardrail.spec import FunctionSpecGuardrail
from digitalhub_runtime_python.entities.function.openinference.models import TensorSpec
from digitalhub_runtime_python.entities.function.openinference.spec import FunctionSpecOpeninference
from digitalhub_runtime_python.entities.function.python.entity import FunctionPython
from digitalhub_runtime_python.entities.function.python.spec import FunctionSpecPython
from digitalhub_runtime_python.entities.run.guardrail_serve.spec import RunSpecGuardrailRunServe
from digitalhub_runtime_python.entities.run.openinference_build.spec import RunSpecOpeninferenceRunBuild
from digitalhub_runtime_python.entities.run.python_build.spec import RunSpecPythonRunBuild
from digitalhub_runtime_python.entities.run.python_job.spec import RunSpecPythonRunJob
from digitalhub_runtime_python.entities.run.python_serve.spec import RunSpecPythonRunServe
from digitalhub_runtime_python.entities.task._base.spec import TaskSpecBuild, TaskSpecServe


def test_function_spec_rejects_unknown_build_parameters():
    with pytest.raises(TypeError, match="unknown_parameter"):
        build_spec(
            FunctionSpecPython,
            source=PythonSourceCode(source="source.py", handler="predict"),
            unknown_parameter=True,
        )


def test_function_specs_validate_action_fields_and_roundtrip():
    with pytest.raises(ValidationError):
        FunctionSpecGuardrail(source=PythonSourceCode(source="source.py", handler="predict"))

    guardrail = FunctionSpecGuardrail(
        source=PythonSourceCode(source="source.py", handler="predict"),
        processing_mode=ProcessingMode.PREPROCESSOR,
    )
    openinference = FunctionSpecOpeninference(
        source={"source": "source.py", "handler": "predict"},
        inputs=[{"name": "features"}],
    )
    restored = FunctionSpecOpeninference.from_dict(openinference.to_dict())

    assert guardrail.processing_mode == ProcessingMode.PREPROCESSOR.value
    assert isinstance(openinference.inputs[0], TensorSpec)
    assert openinference.outputs == []
    assert restored.source.handler == "predict"
    assert restored.inputs[0].name == "features"


def test_source_export_restores_base64_when_export_raises(monkeypatch, tmp_path):
    source = PythonSourceCode(source="source.py", handler="predict", base64="c2NyaXB0")
    function = object.__new__(FunctionPython)
    function.spec = SimpleNamespace(source=source)
    function._context = Mock(return_value=SimpleNamespace(root=tmp_path, ensure_root=Mock(return_value=tmp_path)))
    monkeypatch.setattr(source_entity_module, "has_local_scheme", lambda _: True)
    monkeypatch.setattr(source_entity_module, "write_text", lambda *args: None)
    monkeypatch.setattr(Function, "export", Mock(side_effect=RuntimeError("export failed")))

    with pytest.raises(RuntimeError, match="export failed"):
        function.export()
    assert source.base64 == "c2NyaXB0"


def test_python_builder_routes_top_level_source_arguments():
    builder = registry.get_entity_builder(EntityKinds.FUNCTION_PYTHON.value)

    function = builder.build(
        kind=builder.ENTITY_KIND,
        project="project",
        name="function",
        code="print('hello')",
        handler="main",
        init_function="initialize",
    )

    assert function.spec.source.base64 == "cHJpbnQoJ2hlbGxvJyk="
    assert function.spec.source.handler == "main"
    assert function.spec.source.init_function == "initialize"


def test_task_specs_validate_action_fields():
    build = build_spec(TaskSpecBuild, function="function", instructions=["apt-get update"])
    serve = build_spec(
        TaskSpecServe,
        function="function",
        replicas=2,
        service_type="NodePort",
    )

    assert build.instructions == ["apt-get update"]
    assert serve.replicas == 2
    assert serve.service_type == "NodePort"

    assert build_spec(TaskSpecServe, function="function", replicas=0).replicas == 0
    with pytest.raises(ValidationError):
        build_spec(TaskSpecServe, function="function", replicas=-1)


def test_task_and_run_parameters_are_not_interchangeable():
    with pytest.raises(TypeError, match="service_type"):
        build_spec(TaskSpecBuild, function="function", service_type="NodePort")

    build = build_spec(RunSpecPythonRunBuild, function="function", task="task", instructions=["apt-get update"])
    serve = build_spec(
        RunSpecPythonRunServe,
        function="function",
        task="task",
        replicas=2,
        service_type="NodePort",
    )
    guardrail_serve = build_spec(RunSpecGuardrailRunServe, function="function", task="task", replicas=2)
    openinference_build = build_spec(
        RunSpecOpeninferenceRunBuild,
        function="function",
        task="task",
        instructions=["apt-get update"],
    )

    assert build.instructions == ["apt-get update"]
    assert serve.replicas == 2
    assert serve.service_type == "NodePort"
    assert guardrail_serve.replicas == 2
    assert openinference_build.instructions == ["apt-get update"]

    with pytest.raises(TypeError, match="instructions"):
        build_spec(RunSpecPythonRunJob, function="function", task="task", instructions=["apt-get update"])

    with pytest.raises(TypeError, match="replicas"):
        build_spec(RunSpecPythonRunJob, function="function", task="task", replicas=2)


def test_python_run_specs_keep_run_parameters():
    build = build_spec(
        RunSpecPythonRunBuild,
        function="function",
        task="task",
        inputs={"input": "value"},
        parameters={"parameter": "value"},
    )
    job = build_spec(
        RunSpecPythonRunJob,
        function="function",
        task="task",
        local_execution=True,
    )

    assert build.inputs == {"input": "value"}
    assert build.parameters == {"parameter": "value"}
    assert job.local_execution is True


def test_run_spec_reads_legacy_task_fields():
    spec = RunSpecPythonRunBuild.from_dict(
        {
            "function": "function",
            "task": "task",
            "instructions": ["legacy build instruction"],
            "service_type": "NodePort",
        }
    )

    assert spec.to_dict()["instructions"] == ["legacy build instruction"]
    assert spec.to_dict()["service_type"] == "NodePort"


@pytest.mark.parametrize(
    "kind", [EntityKinds.RUN_PYTHON_BUILD, EntityKinds.RUN_GUARDRAIL_BUILD, EntityKinds.RUN_OPENINFERENCE_BUILD]
)
def test_build_run_status_declares_what_core_writes_after_the_build(kind) -> None:
    status_cls = registry.get_entity_builder(kind.value).ENTITY_STATUS_CLASS

    assert {"outputs", "build"} <= set(status_cls.model_fields)


@pytest.mark.parametrize(
    ("kind", "run_cls"),
    [(EntityKinds.RUN_OPENINFERENCE_BUILD, BuildRun), (EntityKinds.RUN_OPENINFERENCE_SERVE, ServeRun)],
)
def test_openinference_runs_have_tensor_inputs_and_no_entity_inputs(kind, run_cls) -> None:
    spec = {"task": "openinference+serve://p/f:i", "function": "openinference://p/f:i", "inputs": [{"name": "x"}]}

    run = entity_factory.build_entity_from_dict({"kind": kind.value, "project": "p", "id": "i", "spec": spec})

    assert isinstance(run, run_cls)
    assert run.spec.inputs[0].name == "x"
    assert not isinstance(run, EntityIORunMixin)


def test_a_local_python_job_is_created_with_the_spec_core_builds_for_remote_runs(monkeypatch) -> None:
    import digitalhub.entities._processors.context.crud as crud_module
    from digitalhub.entities.task._base.processor import TaskProcessor

    client = Mock()
    client.post.side_effect = lambda path, payload: payload
    monkeypatch.setattr(crud_module, "resolve_client", Mock(return_value=client))
    source = {"source": "main.py", "handler": "main", "lang": "python", "base64": "cHJpbnQoMSk="}
    function = entity_factory.build_entity_from_dict(
        {
            "project": "p",
            "kind": "python",
            "name": "fn",
            "id": "fn-id",
            "metadata": {"project": "p"},
            "spec": {"python_version": "PYTHON3_10", "source": source},
            "status": {},
        },
        entity_type="function",
    )
    task = entity_factory.build_entity_from_dict(
        {
            "project": "p",
            "kind": "python+job",
            "id": "task-id",
            "metadata": {"project": "p"},
            "spec": {"function": "python://p/fn:fn-id", "envs": [{"name": "A", "value": "1"}]},
            "status": {},
        },
        entity_type="task",
    )

    TaskProcessor().build_run(task, "python+job:run", executable=function, local_execution=True, parameters={"x": 1})

    spec = client.post.call_args.kwargs["payload"]["spec"]
    assert spec["source"] == source
    assert spec["python_version"] == "PYTHON3_10"
    assert spec["envs"] == [{"name": "A", "value": "1"}]
    assert spec["parameters"] == {"x": 1}
    assert spec["local_execution"] is True

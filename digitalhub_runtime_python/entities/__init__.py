# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub.plugins import (
    Action,
    BuildRun,
    ExecFamily,
    ExecutableActions,
    FunctionDef,
    RunDef,
    ServeRun,
    SourceBuilderMixin,
    TaskDef,
    TaskSpecFunction,
)

from digitalhub_runtime_python.entities._commons.enums import EntityKinds
from digitalhub_runtime_python.entities.function.guardrail.spec import FunctionSpecGuardrail
from digitalhub_runtime_python.entities.function.openinference.spec import FunctionSpecOpeninference
from digitalhub_runtime_python.entities.function.python.entity import FunctionPython
from digitalhub_runtime_python.entities.function.python.spec import FunctionSpecPython
from digitalhub_runtime_python.entities.run._base.entity import RunBaseBuildRun
from digitalhub_runtime_python.entities.run._base.status import RunStatusBaseBuildRun, RunStatusBaseRun
from digitalhub_runtime_python.entities.run.guardrail_build.spec import RunSpecGuardrailRunBuild
from digitalhub_runtime_python.entities.run.guardrail_serve.spec import RunSpecGuardrailRunServe
from digitalhub_runtime_python.entities.run.openinference_build.spec import RunSpecOpeninferenceRunBuild
from digitalhub_runtime_python.entities.run.openinference_serve.spec import RunSpecOpeninferenceRunServe
from digitalhub_runtime_python.entities.run.python_build.spec import RunSpecPythonRunBuild
from digitalhub_runtime_python.entities.run.python_job.entity import RunPythonRunJob
from digitalhub_runtime_python.entities.run.python_job.spec import RunSpecPythonRunJob
from digitalhub_runtime_python.entities.run.python_serve.entity import RunPythonRunServe
from digitalhub_runtime_python.entities.run.python_serve.spec import RunSpecPythonRunServe
from digitalhub_runtime_python.entities.task._base.spec import TaskSpecBuild, TaskSpecServe

# Imported on first use: the entities register even when the runtime cannot be
# imported, and the import error is reported when a run executes locally.
RUNTIME_PYTHON_JOB_BUILDER = "digitalhub_runtime_python.runtimes.builder:RuntimePythonJobBuilder"

guardrail = ExecFamily(
    executable=FunctionDef(
        EntityKinds.FUNCTION_GUARDRAIL, FunctionSpecGuardrail, entity=FunctionPython, mixins=(SourceBuilderMixin,)
    ),
    actions={
        ExecutableActions.BUILD: Action(
            task=TaskDef(EntityKinds.TASK_GUARDRAIL_BUILD, TaskSpecBuild),
            run=RunDef(
                EntityKinds.RUN_GUARDRAIL_BUILD,
                RunSpecGuardrailRunBuild,
                entity=RunBaseBuildRun,
                status=RunStatusBaseBuildRun,
            ),
        ),
        ExecutableActions.SERVE: Action(
            task=TaskDef(EntityKinds.TASK_GUARDRAIL_SERVE, TaskSpecServe),
            run=RunDef(
                EntityKinds.RUN_GUARDRAIL_SERVE,
                RunSpecGuardrailRunServe,
                entity=RunPythonRunServe,
                status=RunStatusBaseRun,
            ),
        ),
    },
)

openinference = ExecFamily(
    executable=FunctionDef(
        EntityKinds.FUNCTION_OPENINFERENCE,
        FunctionSpecOpeninference,
        entity=FunctionPython,
        mixins=(SourceBuilderMixin,),
    ),
    actions={
        ExecutableActions.BUILD: Action(
            task=TaskDef(EntityKinds.TASK_OPENINFERENCE_BUILD, TaskSpecBuild),
            run=RunDef(
                EntityKinds.RUN_OPENINFERENCE_BUILD,
                RunSpecOpeninferenceRunBuild,
                entity=BuildRun,
                status=RunStatusBaseBuildRun,
            ),
        ),
        ExecutableActions.SERVE: Action(
            task=TaskDef(EntityKinds.TASK_OPENINFERENCE_SERVE, TaskSpecServe),
            run=RunDef(
                EntityKinds.RUN_OPENINFERENCE_SERVE,
                RunSpecOpeninferenceRunServe,
                entity=ServeRun,
                status=RunStatusBaseRun,
            ),
        ),
    },
)

python = ExecFamily(
    executable=FunctionDef(
        EntityKinds.FUNCTION_PYTHON, FunctionSpecPython, entity=FunctionPython, mixins=(SourceBuilderMixin,)
    ),
    actions={
        ExecutableActions.JOB: Action(
            task=TaskDef(EntityKinds.TASK_PYTHON_JOB, TaskSpecFunction),
            run=RunDef(
                EntityKinds.RUN_PYTHON_JOB, RunSpecPythonRunJob, entity=RunPythonRunJob, status=RunStatusBaseRun
            ),
            runtime_builder=RUNTIME_PYTHON_JOB_BUILDER,
        ),
        ExecutableActions.BUILD: Action(
            task=TaskDef(EntityKinds.TASK_PYTHON_BUILD, TaskSpecBuild),
            run=RunDef(
                EntityKinds.RUN_PYTHON_BUILD,
                RunSpecPythonRunBuild,
                entity=RunBaseBuildRun,
                status=RunStatusBaseBuildRun,
            ),
        ),
        ExecutableActions.SERVE: Action(
            task=TaskDef(EntityKinds.TASK_PYTHON_SERVE, TaskSpecServe),
            run=RunDef(
                EntityKinds.RUN_PYTHON_SERVE, RunSpecPythonRunServe, entity=RunPythonRunServe, status=RunStatusBaseRun
            ),
        ),
    },
)

entity_plugins = (
    *guardrail.plugins(),
    *openinference.plugins(),
    *python.plugins(),
)

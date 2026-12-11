# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import shutil
import typing
from collections.abc import Callable

from digitalhub.plugins import Runtime
from digitalhub.utils.logger.logger import get_logger
from typing_extensions import TypeVar

from digitalhub_runtime_python.utils.configuration import import_function_from_source
from digitalhub_runtime_python.utils.inputs import compose_inputs
from digitalhub_runtime_python.utils.outputs import build_new_status, parse_outputs

if typing.TYPE_CHECKING:
    from digitalhub.plugins import Run

    from digitalhub_runtime_python.entities.run._base.spec import RunSpecPython

logger = get_logger(__file__)

PythonRunSpecT = TypeVar("PythonRunSpecT", bound="RunSpecPython", default="RunSpecPython")


class RuntimePythonJob(Runtime[PythonRunSpecT]):
    """
    Runtime Python Job class.

    Runtimes that execute Python code with another spec, as hydra does,
    extend it with their spec: ``RuntimePythonJob[RunSpecHydraRunJob]``.
    """

    def __init__(self, project: str) -> None:
        super().__init__(project)
        self.runtime_dir = self._working_dir("runtime_python")

    def run(self, run: Run[PythonRunSpecT]) -> dict:
        """
        Run function, then remove the runtime directory.
        """
        logger.info("Validating task.")
        self._validate_task(run)

        logger.info("Starting task.")
        spec = run.spec
        project = run.project
        run_key = run.key

        try:
            logger.info("Configuring execution.")
            fnc, wrapped = self._configure_execution(spec)

            logger.info("Composing function arguments.")
            fnc_args = self._compose_args(fnc, spec, project, run.local_execution())

            logger.info("Executing run.")
            if wrapped:
                results: dict = self._execute(fnc, project, run_key, **fnc_args)
            else:
                exec_result = self._execute(fnc, **fnc_args)
                logger.info("Collecting outputs.")
                results = parse_outputs(exec_result, project, run_key)

            status = build_new_status(project, results)
        finally:
            self._cleanup()
        logger.info("Task completed, returning run status.")
        return status

    def _cleanup(self) -> None:
        """
        Remove the runtime directory, with the function source and its bytecode.
        """
        shutil.rmtree(self.runtime_dir, ignore_errors=True)

    def _configure_execution(self, spec: PythonRunSpecT) -> tuple[Callable, bool]:
        """
        Configure execution.
        """
        fnc = import_function_from_source(self.runtime_dir, spec.source or {})
        return fnc, hasattr(fnc, "__wrapped__")

    def _compose_args(self, func: Callable, spec: PythonRunSpecT, project: str, local_execution: bool) -> dict:
        """
        Collect inputs.
        """
        return compose_inputs(spec.inputs or {}, spec.parameters or {}, local_execution, func, project)

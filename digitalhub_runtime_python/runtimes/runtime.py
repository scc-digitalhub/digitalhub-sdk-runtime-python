# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import shutil
import tempfile
import typing
from collections.abc import Callable
from pathlib import Path

from digitalhub.plugins import Runtime, get_logger
from typing_extensions import TypeVar

from digitalhub_runtime_python.utils.configuration import import_function_from_source
from digitalhub_runtime_python.utils.inputs import compose_inputs
from digitalhub_runtime_python.utils.outputs import build_new_status, parse_outputs
from digitalhub_runtime_python.utils.utils import Handler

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

    def run(self, run: Run[PythonRunSpecT]) -> dict:
        """
        Run function in a directory of the run, then remove it.
        """
        logger.info("Validating task.")
        self._validate_task(run)

        logger.info("Starting task.")
        spec = run.spec
        project = run.project
        run_key = run.key

        run_dir = self._run_dir(run)
        try:
            logger.info("Configuring execution.")
            fnc, wrapped = self._configure_execution(spec, run_dir)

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
            self._cleanup(run_dir)
        logger.info("Task completed, returning run status.")
        return status

    def _run_dir(self, run: Run[PythonRunSpecT]) -> Path:
        """
        Create a temporary directory for the run.
        """
        return Path(tempfile.mkdtemp(prefix="runtime_python_"))

    def _cleanup(self, run_dir: Path) -> None:
        """
        Remove the directory of the run, with the function source and its bytecode.
        """
        shutil.rmtree(run_dir, ignore_errors=True)

    def _configure_execution(self, spec: PythonRunSpecT, run_dir: Path) -> tuple[Callable, bool]:
        """
        Configure execution.
        """
        fnc = import_function_from_source(run_dir, spec.source or {})
        return fnc, isinstance(fnc, Handler)

    def _compose_args(self, func: Callable, spec: PythonRunSpecT, project: str, local_execution: bool) -> dict:
        """
        Collect inputs.
        """
        return compose_inputs(spec.inputs or {}, spec.parameters or {}, local_execution, func, project)

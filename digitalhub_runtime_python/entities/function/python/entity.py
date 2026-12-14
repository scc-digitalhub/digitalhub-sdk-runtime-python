# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from typing import Any

from digitalhub.plugins import ExecutableBuildMixin, Function, SourceEntityMixin, eval_py_type, parse_requirements
from typing_extensions import TypeVar

from digitalhub_runtime_python.entities.function._base.spec import FunctionBaseSpec
from digitalhub_runtime_python.entities.function._base.utils import get_current_python_version

FunctionSpecT_co = TypeVar("FunctionSpecT_co", bound="FunctionBaseSpec[Any]", default=FunctionBaseSpec, covariant=True)


class FunctionPython(SourceEntityMixin, ExecutableBuildMixin, Function[FunctionSpecT_co]):
    """
    Python function, also of the guardrail, openinference and ray kinds; hydra extends it.
    """

    def _post_create_hook_before_save(self) -> None:
        """
        Parse function requirements before saving the entity.
        """
        self.spec.python_version = self.spec.python_version or get_current_python_version()
        self.spec.requirements = parse_requirements(self.spec.requirements)

    def _is_inlineable_source(self, path: str) -> bool:
        return eval_py_type(path)

    def run(
        self,
        action: str,
        wait: bool = False,
        log_info: bool = True,
        extensions: list[dict] | None = None,
        **kwargs,
    ):
        """
        Run the function, checking the Python version of a local run first.

        Parameters
        ----------
        action : str
            Action to execute.
        wait : bool
            Whether to wait for execution to complete.
        log_info : bool
            Whether to log information while waiting.
        extensions : list[dict], optional
            Extensions that Core creates with the run, as ``{name, kind, **spec}``:
            the name is optional and every other field goes in the spec.
        **kwargs : dict
            Keyword arguments passed to the run builder.

        Returns
        -------
        Run
            Run instance.
        """
        if kwargs.get("local_execution", False):
            self._check_python_version()

        return super().run(
            action,
            wait=wait,
            log_info=log_info,
            extensions=extensions,
            **kwargs,
        )

    def _check_python_version(self) -> None:
        """Raise when a local run requests a different Python version."""
        python_version = self.spec.python_version
        current_python_version = get_current_python_version()
        if python_version is not None and python_version != current_python_version:
            raise ValueError(
                f"Local execution cannot use python_version='{python_version}'; "
                f"current Python version is {current_python_version}."
            )

# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from typing import Generic

from digitalhub.plugins import HandlerSourceCode, Spec
from typing_extensions import TypeVar

from digitalhub_runtime_python.entities.function._base.models import PythonSourceCode, PythonVersionStr

SourceT = TypeVar("SourceT", bound=HandlerSourceCode, default=PythonSourceCode)


class FunctionBaseSpec(Spec, Generic[SourceT]):
    """Base specification for runtime Python functions, generic on the source model."""

    source: SourceT
    """Source code."""

    python_version: PythonVersionStr | None = None
    """Python version."""

    image: str | None = None
    """Image where the function will be executed."""

    base_image: str | None = None
    """Base image used to build the function image."""

    requirements: list[str] | str | None = None
    """Requirements installed in the function image."""

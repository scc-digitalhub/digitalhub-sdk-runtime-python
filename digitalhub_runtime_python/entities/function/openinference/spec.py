# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from pydantic import Field

from digitalhub_runtime_python.entities.function._base.models import PythonSourceCode
from digitalhub_runtime_python.entities.function._base.spec import FunctionBaseSpec
from digitalhub_runtime_python.entities.function.openinference.models import TensorSpec


class FunctionSpecOpeninference(FunctionBaseSpec[PythonSourceCode]):
    """
    FunctionSpecOpeninference specifications.
    """

    model_name: str | None = None
    "Model name to be used for the function execution"

    inputs: list[TensorSpec] = Field(default_factory=list)
    "Function inputs."

    outputs: list[TensorSpec] = Field(default_factory=list)
    "Function outputs."

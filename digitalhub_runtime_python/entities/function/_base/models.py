# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from enum import Enum
from typing import Annotated, ClassVar

from digitalhub.plugins import HandlerSourceCode
from pydantic import BeforeValidator


class PythonVersion(Enum):
    """
    Python version supported.
    """

    PYTHON3_10 = "PYTHON3_10"
    PYTHON3_11 = "PYTHON3_11"
    PYTHON3_12 = "PYTHON3_12"
    PYTHON3_13 = "PYTHON3_13"
    PYTHON3_14 = "PYTHON3_14"


PythonVersionStr = Annotated[str, BeforeValidator(lambda value: PythonVersion(value).value)]


class PythonSourceCode(HandlerSourceCode):
    """Source code model for Python functions."""

    DEFAULT_LANG: ClassVar[str | None] = "python"
    LANGS: ClassVar[tuple[str, ...] | None] = ("python",)
    REQUIRE_HANDLER: ClassVar[bool] = True
    init_function: str | None = None

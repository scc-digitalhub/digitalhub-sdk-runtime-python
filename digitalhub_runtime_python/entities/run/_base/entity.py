# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import typing

from digitalhub.plugins import BuildRunMixin, EntityIORunMixin, ResultsRunMixin, Run
from typing_extensions import TypeVar

from digitalhub_runtime_python.entities.run._base.status import RunStatusBaseRun

if typing.TYPE_CHECKING:
    from digitalhub_runtime_python.entities.run._base.spec import RunSpecBaseRun

# The spec of the python runs; the job and serve runs have a more precise one.
RunBaseSpecT_co = TypeVar("RunBaseSpecT_co", bound="RunSpecBaseRun", default="RunSpecBaseRun", covariant=True)


class RunBaseRun(EntityIORunMixin, ResultsRunMixin, Run[RunBaseSpecT_co, RunStatusBaseRun]):
    """
    RunPythonRun class.
    """


class RunBaseBuildRun(BuildRunMixin, RunBaseRun):
    """
    RunBaseBuildRun class.
    """

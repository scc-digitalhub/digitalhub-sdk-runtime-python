# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import ServeRunMixin

from digitalhub_runtime_python.entities.run._base.entity import RunBaseRun
from digitalhub_runtime_python.entities.run.python_serve.spec import RunSpecPythonRunServe


class RunPythonRunServe(ServeRunMixin, RunBaseRun[RunSpecPythonRunServe]):
    """
    RunPythonRunServe class.
    """

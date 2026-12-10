# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import LocalExecutionRunMixin

from digitalhub_runtime_python.entities.run._base.entity import RunBaseRun
from digitalhub_runtime_python.entities.run.python_job.spec import RunSpecPythonRunJob


class RunPythonRunJob(LocalExecutionRunMixin, RunBaseRun[RunSpecPythonRunJob]):
    """
    RunPythonRunJob class.
    """

    def set_status(self, status: dict) -> None:
        """
        Patch to merge outputs when updating status.

        Parameters
        ----------
        status : dict
            The status dictionary to update.
        """
        if self.status.outputs is None:
            self.status.outputs = {}
        if "outputs" in status:
            status["outputs"] = {
                **self.status.outputs,
                **status["outputs"],
            }
        return super().set_status(status)

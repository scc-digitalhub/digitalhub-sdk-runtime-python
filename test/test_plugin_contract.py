# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

import pytest
from digitalhub.factory.registry import registry
from digitalhub.utils.exceptions import BuilderError
from plugin_contract import check_plugin_package

from digitalhub_runtime_python.entities._commons.enums import EntityKinds
from digitalhub_runtime_python.runtimes.builder import RuntimePythonJobBuilder

JOB_KINDS = [EntityKinds.TASK_PYTHON_JOB, EntityKinds.RUN_PYTHON_JOB]


def test_runtime_honours_the_plugin_contract() -> None:
    check_plugin_package("digitalhub_runtime_python", kinds=EntityKinds)


@pytest.mark.parametrize("kind", [kind for kind in EntityKinds if kind not in JOB_KINDS])
def test_build_and_serve_kinds_have_no_runtime_in_the_sdk(kind) -> None:
    with pytest.raises(BuilderError, match="its runs execute only in Core"):
        registry.get_runtime_builder(kind.value)


@pytest.mark.parametrize("kind", JOB_KINDS)
def test_job_kinds_have_the_python_job_runtime(kind) -> None:
    assert isinstance(registry.get_runtime_builder(kind.value), RuntimePythonJobBuilder)

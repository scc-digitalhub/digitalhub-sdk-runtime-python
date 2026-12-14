# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub_runtime_python import plugins

# runtime-hydra, runtime-ray and the Python handlers of the Core images import these names from plugins.
PLUGINS_API = (
    "FunctionBaseSpec",
    "FunctionPython",
    "PythonSourceCode",
    "RunBaseBuildRun",
    "RunBaseRun",
    "RunPythonRunJob",
    "RunSpecPython",
    "RunStatusBaseBuildRun",
    "RunStatusBaseRun",
    "RuntimePythonJob",
    "build_new_status",
    "compose_init",
    "compose_inputs",
    "import_function_and_init_from_source",
    "import_function_from_source",
    "parse_outputs",
    "save_function_source",
)


def test_plugins_exports_what_other_runtimes_and_the_core_handlers_use() -> None:
    assert [name for name in PLUGINS_API if not hasattr(plugins, name)] == []

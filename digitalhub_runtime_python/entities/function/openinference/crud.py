# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import typing

from digitalhub.entities.function.crud import new_function

from digitalhub_runtime_python.entities._commons.enums import EntityKinds

if typing.TYPE_CHECKING:
    from digitalhub_runtime_python.entities.function.python.entity import FunctionPython


def new_function_openinference(
    project: str,
    name: str,
    source: dict | None = None,
    code: str | None = None,
    code_src: str | None = None,
    handler: str | None = None,
    init_function: str | None = None,
    lang: str | None = None,
    image: str | None = None,
    base_image: str | None = None,
    python_version: str | None = None,
    requirements: list[str] | str | None = None,
    model_name: str | None = None,
    inputs: list | None = None,
    outputs: list | None = None,
    uuid: str | None = None,
    version: str | None = None,
    description: str | None = None,
    labels: list[str] | None = None,
    embedded: bool = False,
) -> FunctionPython:
    """
    Create an OpenInference function entity.

    Examples
    --------
    Create an OpenInference function from a local source file:

    ```python
    import digitalhub as dh

    function = dh.new_function_openinference(
        project="my-project",
        name="instrumented-model",
        code_src="./model.py",
        handler="predict",
        model_name="my-model",
    )
    ```
    """
    if code is not None and code_src is not None:
        raise ValueError("Only one of 'code' or 'code_src' can be provided.")

    function = new_function(
        project=project,
        name=name,
        kind=EntityKinds.FUNCTION_OPENINFERENCE.value,
        uuid=uuid,
        version=version,
        description=description,
        labels=labels,
        embedded=embedded,
        source=source,
        code=code,
        code_src=code_src,
        handler=handler,
        init_function=init_function,
        lang=lang,
        image=image,
        base_image=base_image,
        python_version=python_version,
        requirements=requirements,
        model_name=model_name,
        inputs=inputs,
        outputs=outputs,
    )
    return typing.cast("FunctionPython", function)

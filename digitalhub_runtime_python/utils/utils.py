# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any

from digitalhub_runtime_python.utils.outputs import collect_outputs


def handler(outputs: list[str] | list[dict[str, Any]] | None = None) -> Callable:
    """
    Decorator that handles the outputs of the function.

    Parameters
    ----------
    outputs : list[str] | list[dict[str, Any]] | None
        One declaration per result of the function, in order. A name
        materializes the result under that name: scalars, dicts, lists and
        None go to the run results, entities and dataframes to its outputs,
        any other type raises TypeError. A dict with ``name``, ``kind`` and
        optional ``spec_kwargs`` logs the result as an entity of that kind.
        Results without a declaration are named ``output_<idx>``.

    Returns
    -------
    Callable
        Decorated function.
    """
    if outputs is None:
        outputs = []

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> dict:
            project_name, run_key = args[0], args[1]
            results = func(*args[2:], **kwargs)
            return collect_outputs(results, outputs, project_name, run_key)

        return wrapper

    return decorator

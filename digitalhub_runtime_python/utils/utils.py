# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any

from digitalhub_runtime_python.utils.outputs import collect_outputs


class Handler:
    """
    Function decorated by ``handler``: called with the project name and the run key first, it collects its outputs.
    """

    def __init__(self, func: Callable, outputs: list[str] | list[dict[str, Any]]) -> None:
        functools.update_wrapper(self, func)
        self.func = func
        self.outputs = outputs

    def __call__(self, project_name: str, run_key: str, *args, **kwargs) -> dict:
        return collect_outputs(self.func(*args, **kwargs), self.outputs, project_name, run_key)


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
        Decorator.
    """

    def decorator(func: Callable) -> Handler:
        return Handler(func, outputs or [])

    return decorator

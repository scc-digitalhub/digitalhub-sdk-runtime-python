# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import inspect
import typing
from collections.abc import Callable
from typing import Any, Protocol

from digitalhub.context.api import get_context
from digitalhub.entities.project.crud import get_project
from digitalhub.factory.entity import entity_factory
from digitalhub.utils.logger.logger import get_logger

if typing.TYPE_CHECKING:
    from digitalhub.plugins import ContextEntity, Project, Run
    from nuclio_sdk import Event

    from digitalhub_runtime_python.entities.run._base.entity import RunBaseRun

logger = get_logger(__file__)


class HandlerContext(Protocol):
    """Nuclio context, with the project and run that the platform handlers set on it."""

    project: Project
    run: Run


def get_project_(project_name: str) -> Project:
    """
    Return a project, wrapping any error in a RuntimeError.
    """
    try:
        return get_project(project_name)
    except Exception as e:
        msg = f"Error during project collection. Exception: {e.__class__}. Error: {e.args}"
        logger.exception(msg)
        raise RuntimeError(msg)


def get_run_(project_name: str) -> RunBaseRun:
    """
    Return the run of the project context, wrapping any error in a RuntimeError.
    """
    try:
        run = get_context(project_name).run
        if run is None:
            raise RuntimeError(f"No run in the context of project '{project_name}'.")
        proj = get_project(project_name)
        # The project returns the class of the kind as the base type.
        return typing.cast("RunBaseRun", proj.get_run(run.key))
    except Exception as e:
        msg = f"Error during run collection. Exception: {e.__class__}. Error: {e.args}"
        logger.exception(msg)
        raise RuntimeError(msg)


def get_entity_inputs(inputs: dict) -> dict[str, ContextEntity]:
    """
    Build the input entities from their dicts, keyed by input name.
    """
    try:
        return {k: entity_factory.build_entity_from_dict(v) for k, v in inputs.items()}
    except Exception as e:
        msg = f"Error during inputs collection. Exception: {e.__class__}. Error: {e.args}"
        logger.exception(msg)
        raise RuntimeError(msg) from e


def compose_inputs(
    inputs: dict,
    parameters: dict,
    local_execution: bool,
    func: Callable,
    project: str | Project,
    context: HandlerContext | None = None,
    event: Event | None = None,
) -> dict:
    """
    Compose the arguments of the function: parameters, input entities, and project, run, context or event when the function asks for them.
    """
    try:
        entity_inputs = get_entity_inputs(inputs)
        fnc_args = {**parameters, **entity_inputs}

        fnc_parameters = inspect.signature(func).parameters

        _has_project = "project" in fnc_parameters
        _has_run = "run" in fnc_parameters
        _has_context = "context" in fnc_parameters
        _has_event = "event" in fnc_parameters

        # In remote executions, a function that asks for the context takes project and run from it
        handler_context = context if _has_context and not local_execution else None

        # Project is reserved keyword argument
        # both in local and remote executions
        if _has_project:
            if handler_context is not None:
                fnc_args["project"] = handler_context.project
            elif isinstance(project, str):
                fnc_args["project"] = get_project_(project)
            else:
                fnc_args["project"] = project

        if handler_context is not None:
            project_name = handler_context.project.name
        elif isinstance(project, str):
            project_name = project
        else:
            project_name = project.name

        if _has_run:
            if handler_context is not None:
                fnc_args["run"] = handler_context.run
            else:
                fnc_args["run"] = get_run_(project_name)

        # Context and event are reserved keyword arguments
        # only in remote executions
        if not local_execution:
            if _has_context:
                fnc_args["context"] = context
            if _has_event:
                fnc_args["event"] = event

        return fnc_args

    except Exception as e:
        msg = f"Error during function arguments compostion. Exception: {e.__class__}. Error: {e.args}"
        logger.exception(msg)
        raise RuntimeError(msg) from e


def compose_init(init_function: Callable, context: Any, parameters: dict) -> dict:
    """
    Compose init function.

    Parameters
    ----------
    init_function : Callable
        Init function.
    context : Any
        Context.
    parameters : dict
        Parameters.

    Returns
    -------
    dict
        Init parameters.
    """
    signature_parameters = dict(inspect.signature(init_function).parameters)
    if "context" not in signature_parameters:
        raise RuntimeError("Init function must have 'context' parameter.")
    signature_parameters.pop("context")
    required_parameters = [
        name for name, param in signature_parameters.items() if param.default is inspect.Parameter.empty
    ]
    unknown = [k for k in parameters if k not in signature_parameters]
    missing = [k for k in required_parameters if k not in parameters]
    if unknown or missing:
        raise RuntimeError(
            f"Init function parameters mismatch. Expected: {list(signature_parameters.keys())}, Got: {list(parameters)}"
        )
    return {**parameters, "context": context}

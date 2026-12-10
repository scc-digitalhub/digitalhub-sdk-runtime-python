import sys

import pytest
from digitalhub.plugins import Spec
from pydantic import ValidationError

from digitalhub_runtime_python.entities.function._base.models import PythonSourceCode, PythonVersion, PythonVersionStr
from digitalhub_runtime_python.entities.function._base.spec import FunctionBaseSpec
from digitalhub_runtime_python.entities.function.guardrail.models import ProcessingMode
from digitalhub_runtime_python.entities.function.guardrail.spec import FunctionSpecGuardrail
from digitalhub_runtime_python.entities.function.openinference.spec import (
    FunctionSpecOpeninference,
)
from digitalhub_runtime_python.entities.function.python.entity import FunctionPython
from digitalhub_runtime_python.entities.function.python.spec import FunctionSpecPython

CURRENT_PYTHON_VERSION = f"PYTHON{sys.version_info.major}_{sys.version_info.minor}"


def test_function_specs_leave_python_version_unset():
    source = PythonSourceCode(source="source.py", handler="predict")

    assert FunctionSpecPython(source=source).python_version is None
    assert FunctionSpecGuardrail(source=source, processing_mode=ProcessingMode.PREPROCESSOR).python_version is None
    assert FunctionSpecOpeninference(source=source).python_version is None


def test_function_specs_share_base_spec():
    for spec_class in (FunctionSpecPython, FunctionSpecGuardrail, FunctionSpecOpeninference):
        assert spec_class.__bases__[0] is FunctionBaseSpec[PythonSourceCode]


@pytest.mark.parametrize(
    "spec_class",
    [FunctionSpecPython, FunctionSpecGuardrail, FunctionSpecOpeninference],
)
def test_function_specs_allow_python_version_to_be_unset(spec_class):
    field = spec_class.model_fields["python_version"]

    assert field.annotation == PythonVersionStr | None
    assert field.default is None


@pytest.mark.parametrize(
    "spec_class",
    [FunctionSpecPython, FunctionSpecGuardrail, FunctionSpecOpeninference],
)
def test_function_specs_keep_shared_source_field(spec_class):
    assert spec_class.model_fields["source"].annotation is PythonSourceCode


def test_python_version_validator_returns_value_string():
    spec = FunctionSpecPython(
        source=PythonSourceCode(source="source.py", handler="predict"),
        python_version=PythonVersion.PYTHON3_11,
    )

    assert isinstance(spec.python_version, str)
    assert spec.python_version == PythonVersion.PYTHON3_11.value

    with pytest.raises(ValidationError):
        FunctionSpecPython(source=PythonSourceCode(source="source.py", handler="predict"), python_version="PYTHON2_7")


def test_function_base_spec_is_a_pydantic_spec():
    assert issubclass(FunctionBaseSpec, Spec)
    assert "source" in FunctionBaseSpec.model_fields


def test_pre_save_hook_defaults_python_version_to_current():
    function = object.__new__(FunctionPython)
    function.spec = FunctionSpecPython(
        source=PythonSourceCode(source="source.py", handler="predict"),
        requirements=[],
    )

    function._post_create_hook_before_save()

    assert function.spec.python_version == CURRENT_PYTHON_VERSION


def test_local_execution_rejects_mismatched_python_version_from_spec():
    mismatch = next(version.value for version in PythonVersion if version.value != CURRENT_PYTHON_VERSION)
    function = object.__new__(FunctionPython)
    function.spec = FunctionSpecPython(
        source=PythonSourceCode(source="source.py", handler="predict"),
        python_version=mismatch,
    )

    with pytest.raises(ValueError, match="Local execution"):
        function.run("run", local_execution=True)

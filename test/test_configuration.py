import pytest

from digitalhub_runtime_python.utils.configuration import (
    import_function_and_init_from_source,
    import_function_from_source,
)


def test_import_function_and_init_needs_a_handler(tmp_path):
    with pytest.raises(RuntimeError, match="no handler"):
        import_function_and_init_from_source({"source": "main.py"}, tmp_path)


def test_import_function_and_init_imports_both_functions(tmp_path):
    (tmp_path / "main.py").write_text("def main():\n    return 1\n\n\ndef init():\n    return 2\n")

    main, init = import_function_and_init_from_source({"handler": "main", "init_function": "init"}, tmp_path)

    assert main() == 1
    assert init is not None and init() == 2


def test_import_function_from_source_without_source_raises_unchanged(tmp_path):
    with pytest.raises(RuntimeError, match="^Function source not found in spec.$"):
        import_function_from_source(tmp_path, {"handler": "main"})

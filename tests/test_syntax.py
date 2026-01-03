import py_compile
import os
import pytest


@pytest.mark.parametrize("relpath", [
    "processor/train_model.py",
    "processor/fraud_detection_stream.py",
    "producer/producer.py",
    "processor/mapreduce/mapper.py",
    "processor/mapreduce/reducer.py",
])
def test_python_syntax_compile(relpath):
    base = os.path.dirname(__file__)
    path = os.path.normpath(os.path.join(base, '..', relpath))
    # Ensure file exists
    assert os.path.exists(path), f"File not found: {path}"
    # Compile to check syntax without executing top-level code
    py_compile.compile(path, doraise=True)

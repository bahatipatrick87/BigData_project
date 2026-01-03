import sys
import subprocess
import os


def run_script(path, input_data: str):
    proc = subprocess.run([sys.executable, path], input=input_data, text=True, capture_output=True)
    return proc


def test_mapper_basic(tmp_path):
    mapper_path = os.path.join(os.path.dirname(__file__), '..', 'processor', 'mapreduce', 'mapper.py')
    mapper_path = os.path.normpath(mapper_path)

    # Create a simple header + one data line matching expected columns (Time + V1..V28 + Amount + Class)
    header = 'Time,' + ','.join([f'V{i}' for i in range(1, 29)]) + ',Amount,Class\n'
    # Build a sample row with Time=3600 (1 hour), V1..V28 = 0.0, Amount=123.45, Class=0
    values = ['3600'] + ['0.0'] * 28 + ['123.45', '0']
    row = ','.join(values) + '\n'

    inp = header + row

    proc = run_script(mapper_path, inp)
    assert proc.returncode == 0, f"Mapper exited non-zero: {proc.stderr}"

    out_lines = [l for l in proc.stdout.splitlines() if l.strip()]
    # Expect one output line: Class \t amount
    assert len(out_lines) == 1
    parts = out_lines[0].split('\t')
    assert parts[0] == '0'  # Class 0
    assert float(parts[1]) == 123.45


def test_reducer_aggregation(tmp_path):
    reducer_path = os.path.join(os.path.dirname(__file__), '..', 'processor', 'mapreduce', 'reducer.py')
    reducer_path = os.path.normpath(reducer_path)

    # Prepare mapper-like output for two lines in same class (class 0)
    mapper_out = '0\t100.0\n0\t50.5\n\n'

    proc = run_script(reducer_path, mapper_out)
    assert proc.returncode == 0, f"Reducer exited non-zero: {proc.stderr}"

    out_lines = [l for l in proc.stdout.splitlines() if l.strip()]
    # Expect one aggregated line for Class 0
    # Reducer prints: "Class: 0, Count: 2, Avg Amount: 75.25"
    assert len(out_lines) == 1
    assert "Class: 0" in out_lines[0]
    assert "Count: 2" in out_lines[0]
    assert "Avg Amount: 75.25" in out_lines[0]

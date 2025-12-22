import subprocess
import sys
from pathlib import Path


def test_run_tests_wrapper_no_prompt_message():
    runner = Path(__file__).parent.parent / 'scripts' / 'run_tests.sh'
    assert runner.exists(), "run_tests.sh debe existir"
    # Ejecutar el wrapper con -q para minimizar output y capturar stdout/stderr
    p = subprocess.run([str(runner), '-q'], capture_output=True, text=True)
    out = p.stdout + p.stderr
    # La frase del asistente no debe aparecer en la salida
    assert 'Necesito una frase más clara' not in out
    assert p.returncode == 0

import subprocess
import sys
from pathlib import Path


def test_run_tests_wrapper_no_prompt_message():
    runner = Path(__file__).parent.parent / "scripts" / "run_tests.sh"
    assert runner.exists(), "run_tests.sh debe existir"

    # Simular un entorno con PROMPT_COMMAND que ejecutaría el mensaje del asistente
    env = dict(**{**__import__("os").environ})
    env["PROMPT_COMMAND"] = (
        'printf "Necesito una frase más clara. Especifica tu objetivo o pregunta concreta.\n"'
    )

    # Ejecutar el wrapper con un comando simple (python -c ...) para validar que limpia el env
    cmd = [
        str(runner),
        sys.executable,
        "-c",
        "import os;print(os.getenv('PROMPT_COMMAND') or '')",
    ]
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=5)
    out = p.stdout + p.stderr

    # La frase del asistente no debe aparecer en la salida
    assert "Necesito una frase más clara" not in out
    assert p.returncode == 0
    assert out.strip() == "" or out.strip().lower() == "none"


def test_clean_exec_clears_prompt_command():
    script = Path(__file__).parent.parent / "scripts" / "clean_exec.sh"
    assert script.exists()

    env = dict(**{**__import__("os").environ})
    env["PROMPT_COMMAND"] = (
        'printf "Necesito una frase más clara. Especifica tu objetivo o pregunta concreta.\n"'
    )

    cmd = [str(script), "/bin/bash", "-lc", 'printf "OK\n"']
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=5)

    assert p.returncode == 0
    assert "OK" in p.stdout
    assert "Necesito una frase más clara" not in p.stdout

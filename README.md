# sistema916

[![CI](https://github.com/Alice16genesis/sistema-916/actions/workflows/ci.yml/badge.svg)](https://github.com/Alice16genesis/sistema-916/actions/workflows/ci.yml)

Sistema916 es un asistente conversacional basado en reglas con identidad de asistente científico interestelar.

Características principales:
- Memoria persistente (nombre y notas con timestamps) en `.sistema916_memory.json`.
- Base de conocimientos persistente (`.sistema916_kb.json`) que aprende hechos con "aprende que ..." / "learn that ...".
- Lectura de archivos de texto con `lee archivo <ruta>` / `read file <path>` (indexa hasta 50 líneas como notas).
- OCR opcional para imágenes con `escanea imagen <ruta>` / `scan image <path>` si tienes `Pillow` y `pytesseract` instalados y Tesseract disponible.
- Bilingüe: detecta español/inglés automáticamente (heurística simple).
- Sistema basado en reglas (sin ML). 

Comandos de ejemplo:
- `mi nombre es Ana`
- `recuerda que estudio astrofísica`
- `aprende que gravedad: atracción entre masas`
- `qué sabes sobre gravedad`
- `lee archivo /ruta/al/archivo.txt`
- `escanea imagen /ruta/a/imagen.png`
- `qué recuerdas`
- `borrar memoria`
- `salir`

Dependencias opcionales para OCR:

```bash
pip install pillow pytesseract
# además, instala Tesseract en el sistema (ej. apt install tesseract-ocr en Debian/Ubuntu)
```

Ejecutar interactivo:

```bash
python3 sistema916.py
```

Ejemplo no interactivo:

```bash
printf "mi nombre es Ana\naprende que gravedad: atracción entre masas\nqué sabes sobre gravedad\nexit\n" | python3 sistema916.py
```

---

## Tests

Run the test suite with the project's wrapper to ensure a clean environment (it unsets common shell variables like `PROMPT_COMMAND` that could print to stdout/stderr and interfere with CI output):

```bash
./scripts/run_tests.sh
# or run a sanitized command:
# ./scripts/run_tests.sh /usr/bin/python3 -c "import os;print(os.getenv('PROMPT_COMMAND'))"
```

If you prefer to run pytest directly, make sure your shell doesn't have `PROMPT_COMMAND` or similar hooks that emit text before commands. If you see the message "Necesito una frase más clara..." when running tests, try `unset PROMPT_COMMAND` in your shell, or use the wrapper above.

For detailed OCR installation instructions and platform-specific steps, see `DOCS/OCR.md`.

### How to run the optional OCR tests locally (developer guide)

If you want to run the OCR-related tests locally (they are optional and skipped when OCR tooling is not available), install the Python and system dependencies and run pytest with the `-k ocr` filter:

```bash
# Debian/Ubuntu example
sudo apt-get update && sudo apt-get install -y tesseract-ocr libtesseract-dev
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install Pillow pytesseract
# run only OCR tests (they are marked/skipped when prerequisites are missing)
pytest -q -k ocr
```

*Note*: The GitHub Actions workflow runs an `ocr` job that installs Tesseract and runs the whole suite; that job is optional and will not fail the main CI run if OCR is not available.


Características principales:
- Memoria persistente (nombre y notas con timestamps) en `.sistema916_memory.json`.
- Base de conocimientos persistente (`.sistema916_kb.json`) que aprende hechos con "aprende que ..." / "learn that ...".
- Lectura de archivos de texto con `lee archivo <ruta>` / `read file <path>` (indexa hasta 50 líneas como notas).
- OCR opcional para imágenes con `escanea imagen <ruta>` / `scan image <path>` si tienes `Pillow` y `pytesseract` instalados y Tesseract disponible.
- Bilingüe: detecta español/inglés automáticamente (heurística simple).
- Sistema basado en reglas (sin ML). 

Comandos de ejemplo:
- `mi nombre es Ana`
- `recuerda que estudio astrofísica`
- `aprende que gravedad: atracción entre masas`
- `qué sabes sobre gravedad`
- `lee archivo /ruta/al/archivo.txt`
- `escanea imagen /ruta/a/imagen.png`
- `qué recuerdas`
- `borrar memoria`
- `salir`

Dependencias opcionales para OCR:

```bash
pip install pillow pytesseract
# además, instala Tesseract en el sistema (ej. apt install tesseract-ocr en Debian/Ubuntu)
```

Ejecutar interactivo:

```bash
python3 sistema916.py
```

Ejemplo no interactivo:

```bash
printf "mi nombre es Ana\naprende que gravedad: atracción entre masas\nqué sabes sobre gravedad\nexit\n" | python3 sistema916.py
```

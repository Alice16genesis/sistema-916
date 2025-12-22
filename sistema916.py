#!/usr/bin/env python3
"""
Sistema916: asistente conversacional basado en reglas.

Reglas y características (requeridas por el usuario):
1) Memoria básica: recuerda el nombre del usuario y notas simples.
2) Bilingüe automático: detecta español/inglés por heurística.
3) Identidad consistente: siempre tono de "Asistente Científico Interestelar".
4) Sistema basado en reglas (no ML): todo con if/elif/else y regex.

Mejoras adicionales (opcional):
- Persistencia JSON para memoria y base de conocimientos (KB).
- Lectura de archivos de texto y OCR opcional para imágenes (si se instalan dependencias).

Comandos principales (ES/EN):
- "mi nombre es ..." / "my name is ..." — guarda nombre
- "recuerda que ..." / "remember that ..." — guarda nota
- "aprende que ..." / "learn that ..." — añade hecho a la KB
- "qué sabes sobre X" / "what do you know about X" — consulta KB
- "lee archivo <ruta>" / "read file <path>" — lee e indexa texto
- "escanea imagen <ruta>" / "scan image <path>" — intenta OCR y lo indexa
- "qué recuerdas" / "what do you remember" — muestra resumen de memoria
- "borrar memoria" / "forget me" — borra memoria persistente
- "salir" / "exit" — terminar
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

# OCR optional at runtime; provide fallbacks for static analysis
if TYPE_CHECKING:
    # Provide names for static analysis without importing at runtime
    from PIL import Image  # type: ignore

try:
    import pytesseract  # type: ignore
    from PIL import Image  # type: ignore

    OCR_AVAILABLE = True
except Exception:
    Image = Any  # type: ignore
    pytesseract = None  # type: ignore
    OCR_AVAILABLE = False


@dataclass
class MemoryNote:
    text: str
    ts: str


class Sistema916:
    def __init__(self, storage_dir: Path | None = None):
        # storage_dir useful for tests (tmp_path)
        self.root = (
            Path(storage_dir) if storage_dir is not None else Path(__file__).parent
        )
        self.memfile = self.root / ".sistema916_memory.json"
        self.kbfile = self.root / ".sistema916_kb.json"
        self.persona = "Asistente Científico Interestelar — calmado, lógico y preciso."
        self.memory = self._load_memory()
        self.kb = self._load_kb()

    # -------- persistence --------
    def _load_memory(self) -> dict:
        if self.memfile.exists():
            try:
                data = json.loads(self.memfile.read_text(encoding="utf-8"))
                # normalize
                return {"name": data.get("name"), "notes": data.get("notes", [])}
            except Exception:
                return {"name": None, "notes": []}
        return {"name": None, "notes": []}

    def _save_memory(self) -> None:
        try:
            self.memfile.write_text(
                json.dumps(self.memory, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except Exception:
            # silent on I/O errors by design
            pass

    def _load_kb(self) -> list:
        if self.kbfile.exists():
            try:
                data = json.loads(self.kbfile.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
            except Exception:
                return []
        return []

    def _save_kb(self) -> None:
        try:
            self.kbfile.write_text(
                json.dumps(self.kb, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except Exception:
            pass

    # -------- utilities --------
    def _now(self) -> str:
        # Use timezone-aware UTC timestamp to avoid deprecated utcnow()
        return datetime.now(timezone.utc).isoformat()

    def detect_language(self, text: str) -> str:
        t = text.lower()
        spanish = [
            "hola",
            "gracias",
            "por",
            "qué",
            "que",
            "adiós",
            "salir",
            "recuerda",
            "mi",
            "me llamo",
            "aprende",
            "lee",
            "escanea",
        ]
        english = [
            "hello",
            "thank",
            "please",
            "bye",
            "exit",
            "remember",
            "my",
            "i'm",
            "i am",
            "what",
            "learn",
            "read",
            "scan",
        ]
        s = sum(1 for w in spanish if w in t)
        e = sum(1 for w in english if w in t)
        if s > e:
            return "es"
        if e > s:
            return "en"
        if re.search(r"[áéíóúñÁÉÍÓÚÑ]", text):
            return "es"
        return "es"  # default Spanish

    # -------- rule actions --------
    def save_name_if_present(self, text: str) -> bool:
        # es patterns
        m = re.search(
            r"\b(?:mi nombre es|me llamo)\s+([A-Za-zÁÉÍÓÚÑáéíóúñ]+)", text, re.I
        )
        if not m:
            m = re.search(r"\b(?:my name is|i am|i'm)\s+([A-Za-z]+)", text, re.I)
        if m:
            name = m.group(1).strip()
            self.memory["name"] = name
            self._save_memory()
            return True
        return False

    def save_note_if_present(self, text: str) -> bool:
        m = re.search(r"\brecuerda que\s+(.+)$", text, re.I)
        if not m:
            m = re.search(r"\bremember that\s+(.+)$", text, re.I)
        if m:
            note = m.group(1).strip()
            self.memory["notes"].append({"text": note, "ts": self._now()})
            self._save_memory()
            return True
        return False

    def add_knowledge_if_present(self, text: str) -> bool:
        # patterns: aprende que TOPIC: FACT  OR aprende que TOPIC es FACT
        m = re.search(r"\baprende que\s+([^:]+):\s*(.+)$", text, re.I)
        if not m:
            m = re.search(r"\baprende que\s+(.+?)\s+es\s+(.+)$", text, re.I)
        if not m:
            m = re.search(r"\blearn that\s+([^:]+):\s*(.+)$", text, re.I)
        if not m:
            m = re.search(r"\blearn that\s+(.+?)\s+is\s+(.+)$", text, re.I)
        if m:
            topic = m.group(1).strip().lower()
            fact = m.group(2).strip()
            self.kb.append({"topic": topic, "fact": fact, "ts": self._now()})
            self._save_kb()
            return True
        return False

    def query_knowledge(self, text: str, lang: str) -> str | None:
        m = re.search(r"\bqué sabes sobre\s+(.+)$", text, re.I)
        if not m:
            m = re.search(r"\bwhat do you know about\s+(.+)$", text, re.I)
        if m:
            topic = m.group(1).strip().lower()
            matches = [
                e for e in self.kb if topic in e["topic"] or topic in e["fact"].lower()
            ]
            if not matches:
                return (
                    f"No tengo hechos guardados sobre '{topic}'. Puedes enseñarme con 'aprende que ...'."
                    if lang == "es"
                    else f"I do not have stored facts about '{topic}'. You can teach me with 'learn that ...'."
                )
            lines = [(f"- {e['fact']} (sobre '{e['topic']}')") for e in matches]
            header = (
                "He almacenado los siguientes hechos:"
                if lang == "es"
                else "I have the following facts:"
            )
            return "\n".join([header] + lines)
        return None

    def read_file(self, path: str, lang: str) -> str:
        p = Path(path)
        if not p.exists():
            return (
                f"Archivo no encontrado: {path}"
                if lang == "es"
                else f"File not found: {path}"
            )
        try:
            content = p.read_text(encoding="utf-8")
        except Exception:
            return (
                "No se puede leer el archivo (codificación o permisos)."
                if lang == "es"
                else "Unable to read file (encoding or permission)."
            )
        lines = [ln.strip() for ln in content.splitlines() if ln.strip()]
        for ln in lines[:50]:
            self.memory["notes"].append(
                {"text": f"From {p.name}: {ln}", "ts": self._now()}
            )
        self._save_memory()
        return (
            f"Leídas {len(lines)} líneas de {p.name} y guardadas como notas (hasta 50)."
            if lang == "es"
            else f"Read {len(lines)} lines from {p.name} and stored as notes (up to 50)."
        )

    def scan_image(self, path: str, lang: str) -> str:
        p = Path(path)
        if not p.exists():
            return (
                f"Archivo no encontrado: {path}"
                if lang == "es"
                else f"File not found: {path}"
            )
        if not OCR_AVAILABLE:
            return (
                "OCR no disponible. Instala Pillow y pytesseract y Tesseract."
                if lang == "es"
                else "OCR not available. Install Pillow and pytesseract and Tesseract."
            )
        try:
            img = Image.open(p)
            text = pytesseract.image_to_string(img)
            if not text.strip():
                return (
                    "No se encontró texto en la imagen."
                    if lang == "es"
                    else "No text found in image."
                )
            self.memory["notes"].append(
                {"text": f"OCR {p.name}: {text.strip()}", "ts": self._now()}
            )
            self._save_memory()
            return (
                "OCR completado. Texto extraído guardado como nota."
                if lang == "es"
                else "OCR successful. Extracted text stored as a note."
            )
        except Exception:
            return (
                "OCR falló (error al abrir o procesar la imagen)."
                if lang == "es"
                else "OCR failed (error opening or processing image)."
            )

    # -------- main rule-based responder --------
    def get_memory_summary(self, lang: str) -> str:
        name = self.memory.get("name")
        notes = self.memory.get("notes", [])
        if lang == "es":
            parts = [self.persona]
            if name:
                parts.append(f"Recuerdo que te llamas {name}.")
            if notes:
                parts.append(f"Tengo {len(notes)} notas guardadas.")
            if not name and not notes:
                parts.append("Actualmente no recuerdo detalles personales.")
            return " ".join(parts)
        else:
            parts = [self.persona]
            if name:
                parts.append(f"I remember your name is {name}.")
            if notes:
                parts.append(f"I have {len(notes)} notes stored.")
            if not name and not notes:
                parts.append("I currently do not recall personal details.")
            return " ".join(parts)

    def respond(self, text: str) -> str:
        text = (text or "").strip()
        if not text:
            # empty input -> ask for clarification in default language (Spanish)
            return "Necesito una frase más clara. Especifica tu objetivo o pregunta concreta."
        lang = self.detect_language(text)

        # 1. Save name / notes / knowledge
        if self.save_name_if_present(text):
            return (
                "Entendido. Recordaré tu nombre."
                if lang == "es"
                else "Acknowledged. I will remember your name."
            )
        if self.save_note_if_present(text):
            return (
                "Anotado. He guardado esa información."
                if lang == "es"
                else "Noted. I have stored that information."
            )
        if self.add_knowledge_if_present(text):
            return "Conocimiento almacenado." if lang == "es" else "Knowledge stored."

        # 2. File / image ingestion
        if re.search(r"\blee archivo\b|\bread file\b", text, re.I):
            r = self.read_file(
                re.sub(
                    r"^.*?\b(lee archivo|read file)\b", "", text, flags=re.I
                ).strip(),
                lang,
            )
            return r
        if re.search(r"\bescanea imagen\b|\bscan image\b", text, re.I):
            r = self.scan_image(
                re.sub(
                    r"^.*?\b(escanea imagen|scan image)\b", "", text, flags=re.I
                ).strip(),
                lang,
            )
            return r

        # 3. Query KB
        q = self.query_knowledge(text, lang)
        if q:
            return q

        # 4. Special commands
        if re.search(
            r"\b(qué recuerdas|que recuerdas|qué recuerdo|what do you remember|what do you recall)\b",
            text,
            re.I,
        ):
            return self.get_memory_summary(lang)
        if re.search(
            r"\b(borrar memoria|olvida( lo|lo| todo)?|forget me|clear memory|clear data)\b",
            text,
            re.I,
        ):
            self.memory = {"name": None, "notes": []}
            try:
                if self.memfile.exists():
                    self.memfile.unlink()
            except Exception:
                pass
            return "Memoria borrada." if lang == "es" else "Memory cleared."

        if re.search(r"\b(salir|adiós|adios|bye|exit)\b", text, re.I):
            return (
                "Adiós. Si necesitas más ayuda, estaré aquí."
                if lang == "es"
                else "Farewell. If you need further assistance, I will be here."
            )

        if re.search(
            r"\b(quién eres|quien eres|who are you|what are you)\b", text, re.I
        ):
            return (
                (
                    self.persona
                    + " Opero mediante reglas explícitas y mantengo una memoria breve del usuario."
                )
                if lang == "es"
                else (
                    self.persona
                    + " I operate by explicit rule patterns and maintain a brief memory of the user."
                )
            )

        if re.search(r"\b(hola|hello)\b", text, re.I):
            name = self.memory.get("name")
            return (
                f"Hola{', ' + name if name else ''}. ¿En qué puedo ayudarte con precisión?"
                if lang == "es"
                else f"Hello{', ' + name if name else ''}. How may I assist you with precise information?"
            )

        if re.search(r"\b(gracias|thank you|thanks)\b", text, re.I):
            return (
                "De nada. Quedo disponible para asistencia lógica."
                if lang == "es"
                else "You're welcome. I remain available for logical assistance."
            )

        if re.search(r"\b(temperatura|temperature|clima|weather)\b", text, re.I):
            return (
                "No puedo acceder a datos en vivo. Proporciona condiciones y las razonaré lógicamente."
                if lang == "es"
                else "I cannot access live data. Provide conditions and I will reason them logically."
            )

        # fallback
        return (
            "Necesito una frase más clara. Especifica tu objetivo o pregunta concreta."
            if lang == "es"
            else "I need a clearer statement of intent. Please specify your goal or ask a concrete question."
        )


# ------- CLI / small runner -------
def repl():
    bot = Sistema916()
    # piped mode
    if not sys.stdin.isatty():
        for line in sys.stdin.read().splitlines():
            if not line.strip():
                continue
            out = bot.respond(line)
            print(out)
            if re.search(r"\b(salir|adiós|adios|bye|exit)\b", line, re.I):
                break
        return

    # interactive
    print(
        "Sistema916 — asistente científico interestelar (reglas). Escribe 'ayuda' o 'help'."
    )
    while True:
        try:
            text = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo.")
            break
        if not text:
            continue
        if text.lower() in ("ayuda", "help"):
            print(
                "Comandos: 'salir'/'exit', 'qué recuerdas'/'what do you remember', 'recuerda que ...'/'remember that ...', 'mi nombre es ...'/'my name is ...', 'aprende que ...', 'qué sabes sobre ...', 'lee archivo <ruta>', 'escanea imagen <ruta>', 'borrar memoria'."
            )
            continue
        resp = bot.respond(text)
        print(resp)
        if re.search(r"\b(salir|adiós|adios|bye|exit)\b", text, re.I):
            break


if __name__ == "__main__":
    repl()

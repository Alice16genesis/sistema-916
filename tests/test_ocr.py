import shutil
import pytest
from pathlib import Path

from sistema916 import Sistema916, OCR_AVAILABLE


@pytest.mark.skipif(not OCR_AVAILABLE, reason="Pillow/pytesseract not available")
@pytest.mark.skipif(shutil.which("tesseract") is None, reason="tesseract binary not found in PATH")
def test_scan_image_extracts_text(tmp_path):
    # generate a simple image with text using PIL
    from PIL import Image, ImageDraw, ImageFont

    img_path = tmp_path / "ocr_sample.png"

    img = Image.new("RGB", (200, 60), color=(255, 255, 255))
    d = ImageDraw.Draw(img)
    # Use a simple font; default is fine
    d.text((10, 10), "hola", fill=(0, 0, 0))
    img.save(img_path)

    bot = Sistema916(storage_dir=tmp_path)
    resp = bot.scan_image(str(img_path), 'es')

    # scan_image returns a success message when text is stored
    assert resp is not None
    assert "OCR" in resp or "texto" in resp.lower() or "Extracted" in resp
    # verify the note was stored in memory
    assert any('OCR' in n['text'] or 'hola' in n['text'].lower() for n in bot.memory.get('notes', []))

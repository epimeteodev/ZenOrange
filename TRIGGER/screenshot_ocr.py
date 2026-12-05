import os
import ctypes
import shutil

import pytesseract
from PIL import Image, ImageGrab

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

# Find tesseract.exe if it isn't on PATH
if not shutil.which("tesseract"):
    for path in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
    ):
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            break


def capture_screen(all_screens: bool = False) -> Image.Image:
    """Return a screenshot as a PIL image (kept in memory only).
    all_screens=False captures the primary monitor,
    all_screens=True captures every monitor combined."""
    img = ImageGrab.grab(all_screens=all_screens)
    return img.convert("RGB")


def get_screen_text(lang: str = "eng", all_screens: bool = False) -> str:
    """Take a screenshot and return the text found in it."""
    img = capture_screen(all_screens=all_screens)
    return pytesseract.image_to_string(img.convert("L"), lang=lang).strip()


if __name__ == "__main__":
    print(get_screen_text())
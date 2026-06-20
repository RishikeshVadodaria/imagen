"""Image loading and saving."""

from pathlib import Path
from PIL import Image


def load_image(path: str | Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def save_image(img: Image.Image, path: str | Path, quality: int = 95):
    path = Path(path)
    if path.suffix.lower() in (".jpg", ".jpeg"):
        img.convert("RGB").save(path, quality=quality)
    else:
        img.save(path)

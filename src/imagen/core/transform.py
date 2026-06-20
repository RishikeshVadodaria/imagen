"""Image transforms: crop, resize, rotate, flip."""

from PIL import Image


def crop(img: Image.Image, left: int, top: int, right: int, bottom: int) -> Image.Image:
    return img.crop((left, top, right, bottom))


def resize(img: Image.Image, width: int, height: int) -> Image.Image:
    return img.resize((width, height), Image.LANCZOS)


def rotate(img: Image.Image, degrees: float) -> Image.Image:
    return img.rotate(degrees, expand=True, resample=Image.BICUBIC)


def flip_horizontal(img: Image.Image) -> Image.Image:
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def flip_vertical(img: Image.Image) -> Image.Image:
    return img.transpose(Image.FLIP_TOP_BOTTOM)

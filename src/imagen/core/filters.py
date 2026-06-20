"""Filter engine — trending social media + custom artistic filters."""

from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
import pilgram2


# ─── Instagram / Social Filters (via pilgram2) ────────────────────────────────

def _pilgram(img: Image.Image, fn) -> Image.Image:
    """Apply a pilgram2 filter and return as RGBA."""
    rgb = img.convert("RGB")
    result = fn(rgb)
    return result.convert("RGBA")


def clarendon(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.clarendon)

def juno(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.juno)

def lark(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.lark)

def lofi(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.lofi)

def ludwig(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.ludwig)

def sierra(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.sierra)

def nashville(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.nashville)

def kelvin(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.kelvin)

def xpro2(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.xpro2)

def valencia(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.valencia)

def walden(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.walden)

def hudson(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.hudson)

def earlybird(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.earlybird)

def inkwell(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.inkwell)

def moon(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.moon)

def slumber(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.slumber)

def perpetua(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.perpetua)

def aden(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.aden)

def brooklyn(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.brooklyn)

def gingham(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.gingham)

def mayfair(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.mayfair)

def rise(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.rise)

def toaster(img: Image.Image) -> Image.Image:
    return _pilgram(img, pilgram2.toaster)


# ─── Custom Artistic Filters ──────────────────────────────────────────────────

def warm_film(img: Image.Image) -> Image.Image:
    """Warm vintage film look."""
    img = ImageEnhance.Color(img).enhance(0.85)
    img = ImageEnhance.Contrast(img).enhance(1.1)
    arr = np.array(img, dtype=np.float32)
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.08, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.9, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def cool_tone(img: Image.Image) -> Image.Image:
    """Cool blue-shifted tone."""
    img = ImageEnhance.Color(img).enhance(0.9)
    arr = np.array(img, dtype=np.float32)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 1.12, 0, 255)
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 0.92, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def grayscale(img: Image.Image) -> Image.Image:
    return img.convert("L").convert(img.mode)


def high_contrast_bw(img: Image.Image) -> Image.Image:
    img = img.convert("L")
    img = ImageEnhance.Contrast(img).enhance(1.5)
    return img.convert("RGBA")


def cyberpunk(img: Image.Image) -> Image.Image:
    """Neon-lit cyberpunk: high contrast, teal shadows, magenta highlights."""
    img = ImageEnhance.Contrast(img).enhance(1.3)
    img = ImageEnhance.Color(img).enhance(1.4)
    arr = np.array(img, dtype=np.float32)
    # Teal in shadows, magenta in highlights
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    shadow_mask = (luma < 100).astype(np.float32)
    highlight_mask = (luma > 160).astype(np.float32)
    # Teal shadows
    arr[:, :, 1] += shadow_mask * 20
    arr[:, :, 2] += shadow_mask * 30
    # Magenta highlights
    arr[:, :, 0] += highlight_mask * 25
    arr[:, :, 2] += highlight_mask * 15
    arr = np.clip(arr, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def retro_glow(img: Image.Image) -> Image.Image:
    """Vintage warm glow with soft light leak."""
    img = ImageEnhance.Contrast(img).enhance(0.9)
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    # Warm shift
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.1, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] * 1.02, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.85, 0, 255)
    # Light leak gradient from top-right
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    leak = np.clip((x / w + (1 - y / h)) - 0.8, 0, 1) * 60
    arr[:, :, 0] = np.clip(arr[:, :, 0] + leak, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] + leak * 0.5, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def film_grain(img: Image.Image) -> Image.Image:
    """Add realistic film grain texture."""
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, 12, arr.shape[:2]).astype(np.float32)
    for c in range(min(3, arr.shape[2])):
        arr[:, :, c] = np.clip(arr[:, :, c] + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def vignette(img: Image.Image) -> Image.Image:
    """Dark vignette edges."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = h / 2, w / 2
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    max_dist = np.sqrt(cx ** 2 + cy ** 2)
    v = 1.0 - np.clip((dist / max_dist - 0.4) * 1.5, 0, 1) * 0.7
    for c in range(min(3, arr.shape[2])):
        arr[:, :, c] *= v
    arr = np.clip(arr, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def golden_hour(img: Image.Image) -> Image.Image:
    """Warm golden-hour sunset tones."""
    img = ImageEnhance.Brightness(img).enhance(1.05)
    img = ImageEnhance.Color(img).enhance(1.2)
    arr = np.array(img, dtype=np.float32)
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.15, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] * 1.05, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.8, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def moody_teal(img: Image.Image) -> Image.Image:
    """Moody teal-orange color grade (cinematic)."""
    img = ImageEnhance.Contrast(img).enhance(1.15)
    img = ImageEnhance.Color(img).enhance(0.9)
    arr = np.array(img, dtype=np.float32)
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    shadow = (luma < 120).astype(np.float32)
    highlight = (luma >= 120).astype(np.float32)
    # Teal shadows
    arr[:, :, 1] += shadow * 12
    arr[:, :, 2] += shadow * 20
    arr[:, :, 0] -= shadow * 8
    # Orange highlights
    arr[:, :, 0] += highlight * 15
    arr[:, :, 1] += highlight * 5
    arr[:, :, 2] -= highlight * 10
    arr = np.clip(arr, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def dreamy(img: Image.Image) -> Image.Image:
    """Soft dreamy glow — bloom + desaturation."""
    blurred = img.filter(ImageFilter.GaussianBlur(8))
    from PIL import ImageChops
    img = ImageChops.lighter(img, blurred)
    img = ImageEnhance.Color(img).enhance(0.7)
    img = ImageEnhance.Brightness(img).enhance(1.05)
    return img


def faded_polaroid(img: Image.Image) -> Image.Image:
    """Faded polaroid: lifted blacks, warm cast, low contrast."""
    img = ImageEnhance.Contrast(img).enhance(0.8)
    arr = np.array(img, dtype=np.float32)
    # Lift blacks
    arr[:, :, :3] = arr[:, :, :3] * 0.85 + 30
    # Warm cast
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.05, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.9, 0, 255)
    arr = np.clip(arr, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def neon(img: Image.Image) -> Image.Image:
    """Neon pop: extreme saturation + edge glow."""
    img = ImageEnhance.Color(img).enhance(2.0)
    img = ImageEnhance.Contrast(img).enhance(1.2)
    edges = img.filter(ImageFilter.FIND_EDGES)
    edges = ImageEnhance.Brightness(edges).enhance(0.3)
    from PIL import ImageChops
    return ImageChops.add(img, edges)


def sunset_vibes(img: Image.Image) -> Image.Image:
    """Orange-pink gradient overlay for sunset feel."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    gradient = np.linspace(0, 1, h).reshape(h, 1).astype(np.float32)
    arr[:, :, 0] = np.clip(arr[:, :, 0] + gradient * 30, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] - gradient * 10, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] + (1 - gradient) * 20, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


# ─── Selective Blur / Focus ───────────────────────────────────────────────────

def iris_blur(img: Image.Image) -> Image.Image:
    """Circular focus — sharp center, blurred edges."""
    arr = np.array(img, dtype=np.float32)
    blurred = np.array(img.filter(ImageFilter.GaussianBlur(12)), dtype=np.float32)
    h, w = arr.shape[:2]
    y, x = np.ogrid[:h, :w]
    cy, cx = h / 2, w / 2
    r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    max_r = min(h, w) * 0.35
    mask = np.clip((r - max_r) / (max_r * 0.5), 0, 1)[..., np.newaxis]
    out = arr * (1 - mask) + blurred * mask
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def radial_blur(img: Image.Image) -> Image.Image:
    """Spinning blur from center."""
    from PIL import ImageChops
    layers = [img]
    for angle in (1, -1, 2, -2, 3):
        layers.append(img.rotate(angle, resample=Image.BILINEAR))
    out = layers[0]
    for layer in layers[1:]:
        out = ImageChops.add(out, layer, scale=2)
    return ImageEnhance.Contrast(out).enhance(1.2)


def tilt_shift(img: Image.Image) -> Image.Image:
    """Miniature scene — sharp horizontal band, blurred top/bottom."""
    arr = np.array(img, dtype=np.float32)
    blurred = np.array(img.filter(ImageFilter.GaussianBlur(8)), dtype=np.float32)
    h, w = arr.shape[:2]
    y = np.linspace(0, 1, h).reshape(h, 1, 1)
    # Sharp band at 0.35-0.65
    mask = np.clip(np.minimum(np.abs(y - 0.3) / 0.15, np.abs(y - 0.7) / 0.15), 0, 1)
    mask = np.minimum(mask, 1.0)
    # Outside the band is 1 (blurred), inside is 0 (sharp)
    band_mask = 1.0 - np.clip(1.0 - np.abs(y - 0.5) / 0.2, 0, 1)
    out = arr * (1 - band_mask) + blurred * band_mask
    out = np.clip(out, 0, 255)
    result = Image.fromarray(out.astype(np.uint8), img.mode)
    return ImageEnhance.Color(result).enhance(1.3)


def gradient_blur(img: Image.Image) -> Image.Image:
    """Smooth top-to-bottom blur gradient."""
    arr = np.array(img, dtype=np.float32)
    blurred = np.array(img.filter(ImageFilter.GaussianBlur(10)), dtype=np.float32)
    h = arr.shape[0]
    mask = np.linspace(0, 1, h).reshape(h, 1, 1)
    out = arr * (1 - mask) + blurred * mask
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


# ─── Artistic Effects ─────────────────────────────────────────────────────────

def sketch_pencil(img: Image.Image) -> Image.Image:
    """Hand-drawn pencil sketch."""
    gray = img.convert("L")
    inverted = np.array(gray, dtype=np.float32)
    inverted = 255 - inverted
    blur_inv = Image.fromarray(inverted.astype(np.uint8)).filter(ImageFilter.GaussianBlur(21))
    blur_arr = np.array(blur_inv, dtype=np.float32)
    gray_arr = np.array(gray, dtype=np.float32)
    # Dodge blend
    sketch = np.where(blur_arr != 0, np.clip(gray_arr * 256.0 / (256.0 - blur_arr + 1), 0, 255), 255)
    return Image.fromarray(sketch.astype(np.uint8)).convert(img.mode)


def cartoon(img: Image.Image) -> Image.Image:
    """Cartoon/anime style — quantized colors + edges."""
    rgb = img.convert("RGB")
    quantized = rgb.quantize(colors=12, method=Image.Quantize.MEDIANCUT).convert("RGB")
    quantized = quantized.convert(img.mode)
    # Edge detection
    edges = img.convert("L").filter(ImageFilter.FIND_EDGES)
    edges = ImageEnhance.Contrast(edges).enhance(2.0)
    edges_arr = np.array(edges, dtype=np.float32)
    # Combine
    out_arr = np.array(quantized, dtype=np.float32)
    edge_mask = (edges_arr > 30).astype(np.float32)
    for c in range(min(3, out_arr.shape[2])):
        out_arr[:, :, c] *= (1 - edge_mask * 0.8)
    return Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8), img.mode)


def line_art(img: Image.Image) -> Image.Image:
    """Clean black outlines on white."""
    gray = img.convert("L")
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edges = ImageEnhance.Contrast(edges).enhance(3.0)
    # Invert so lines are black on white
    arr = 255 - np.array(edges)
    # Threshold
    arr = np.where(arr < 200, 0, 255).astype(np.uint8)
    return Image.fromarray(arr).convert(img.mode)


def watercolor(img: Image.Image) -> Image.Image:
    """Painted watercolor look."""
    # Multiple median filter passes for paint effect
    out = img
    for _ in range(3):
        out = out.filter(ImageFilter.MedianFilter(size=7))
    out = ImageEnhance.Color(out).enhance(1.4)
    out = ImageEnhance.Contrast(out).enhance(0.9)
    # Add slight edge for paint strokes
    edges = img.convert("L").filter(ImageFilter.FIND_EDGES)
    edges_arr = np.array(edges, dtype=np.float32)
    out_arr = np.array(out, dtype=np.float32)
    edge_mask = np.clip(edges_arr / 255.0 * 0.2, 0, 0.2)[..., np.newaxis]
    out_arr = out_arr * (1 - edge_mask)
    return Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8), img.mode)


def sepia(img: Image.Image) -> Image.Image:
    """Classic sepia vintage."""
    arr = np.array(img, dtype=np.float32)
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    arr[:, :, 0] = np.clip(gray * 1.2, 0, 255)
    arr[:, :, 1] = np.clip(gray * 1.0, 0, 255)
    arr[:, :, 2] = np.clip(gray * 0.8, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


# ─── Crazy Effects ────────────────────────────────────────────────────────────

def glitch(img: Image.Image) -> Image.Image:
    """RGB channel split + scan line corruption."""
    arr = np.array(img)
    h, w = arr.shape[:2]
    out = arr.copy()
    shift = w // 30
    out[:, shift:, 0] = arr[:, :-shift, 0]
    out[:, :-shift, 2] = arr[:, shift:, 2]
    rng = np.random.default_rng(42)
    for _ in range(h // 20):
        y = rng.integers(0, h)
        band = rng.integers(2, 8)
        offset = rng.integers(-20, 20)
        out[y:y+band] = np.roll(out[y:y+band], offset, axis=1)
    return Image.fromarray(out, img.mode)


def glitch_cyan_magenta(img: Image.Image) -> Image.Image:
    """Cyan/magenta channel split based on image tones."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    shift = w // 25
    out = arr.copy()
    # Cyan layer (G+B) shifted left
    cyan = (arr[:, :, 1] + arr[:, :, 2]) / 2
    # Magenta layer (R+B) shifted right
    magenta = (arr[:, :, 0] + arr[:, :, 2]) / 2
    out[:, shift:, 1] = np.clip(out[:, shift:, 1] * 0.5 + cyan[:, :-shift] * 0.5, 0, 255)
    out[:, :-shift, 0] = np.clip(out[:, :-shift, 0] * 0.5 + magenta[:, shift:] * 0.5, 0, 255)
    # Corruption bands
    rng = np.random.default_rng(7)
    for _ in range(h // 25):
        y = rng.integers(0, h)
        band = rng.integers(1, 6)
        out[y:y+band] = np.roll(out[y:y+band], rng.integers(-15, 15), axis=1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def glitch_warm(img: Image.Image) -> Image.Image:
    """Warm glitch — orange/yellow channel split from image highlights."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    shift = w // 20
    out = arr.copy()
    # Orange channel (R+G) shifted
    orange = (arr[:, :, 0] * 0.7 + arr[:, :, 1] * 0.3)
    out[:, shift:, 0] = np.clip(orange[:, :-shift], 0, 255)
    out[:, shift:, 1] = np.clip(arr[:, :-shift, 1] * 0.8 + orange[:, :-shift] * 0.2, 0, 255)
    # Yellow artifacts in dark areas
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    dark = (luma < 80).astype(np.float32)
    out[:, :, 0] += dark * 30
    out[:, :, 1] += dark * 25
    # Scan corruption
    rng = np.random.default_rng(13)
    for _ in range(h // 18):
        y = rng.integers(0, h)
        band = rng.integers(2, 5)
        out[y:y+band] = np.roll(out[y:y+band], rng.integers(-25, 25), axis=1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def glitch_cool(img: Image.Image) -> Image.Image:
    """Cool glitch — teal/purple split from image shadows."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    shift = w // 22
    out = arr.copy()
    # Teal (G+B) in shadows shifted down-left
    teal = (arr[:, :, 1] * 0.4 + arr[:, :, 2] * 0.6)
    # Purple (R+B) in highlights shifted up-right
    purple = (arr[:, :, 0] * 0.5 + arr[:, :, 2] * 0.5)
    out[shift:, :, 1] = np.clip(out[shift:, :, 1] * 0.6 + teal[:-shift, :] * 0.4, 0, 255)
    out[:-shift, :, 0] = np.clip(out[:-shift, :, 0] * 0.6 + purple[shift:, :] * 0.4, 0, 255)
    out[:-shift, :, 2] = np.clip(out[:-shift, :, 2] * 0.7 + purple[shift:, :] * 0.3, 0, 255)
    # Vertical tear bands
    rng = np.random.default_rng(99)
    for _ in range(w // 40):
        x = rng.integers(0, w)
        bw = rng.integers(2, 8)
        out[:, x:x+bw] = np.roll(out[:, x:x+bw], rng.integers(-20, 20), axis=0)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def glitch_adaptive(img: Image.Image) -> Image.Image:
    """Adaptive glitch — analyzes dominant colors and splits those channels."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    out = arr.copy()
    # Find dominant channel
    means = [arr[:, :, 0].mean(), arr[:, :, 1].mean(), arr[:, :, 2].mean()]
    dominant = int(np.argmax(means))
    secondary = int(np.argmin(means))
    # Split dominant channel right, secondary left
    shift = w // 20
    out[:, shift:, dominant] = arr[:, :-shift, dominant]
    out[:, :-shift, secondary] = arr[:, shift:, secondary]
    # Add complementary color noise in mid-tones
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    mid = ((luma > 80) & (luma < 180)).astype(np.float32)
    complement = (dominant + 2) % 3
    rng = np.random.default_rng(55)
    noise = rng.normal(0, 15, (h, w)).astype(np.float32)
    out[:, :, complement] += mid * noise
    # Horizontal tears
    for _ in range(h // 15):
        y = rng.integers(0, h)
        band = rng.integers(1, 6)
        out[y:y+band] = np.roll(out[y:y+band], rng.integers(-30, 30), axis=1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)



def thermal(img: Image.Image) -> Image.Image:
    """Fake thermal/heat vision (JET colormap)."""
    gray = np.array(img.convert("L"), dtype=np.float32) / 255.0
    # JET-like colormap
    r = np.clip(1.5 - np.abs(gray - 0.75) * 4, 0, 1)
    g = np.clip(1.5 - np.abs(gray - 0.5) * 4, 0, 1)
    b = np.clip(1.5 - np.abs(gray - 0.25) * 4, 0, 1)
    out = np.stack([r, g, b], axis=-1) * 255
    result = Image.fromarray(out.astype(np.uint8), "RGB").convert(img.mode)
    return result


def pixel_art(img: Image.Image) -> Image.Image:
    """8-bit retro pixel art."""
    rgb = img.convert("RGB")
    small = rgb.resize((rgb.size[0] // 8, rgb.size[1] // 8), Image.BILINEAR)
    small = small.quantize(colors=16, method=Image.Quantize.MEDIANCUT).convert("RGB")
    return small.resize(img.size, Image.NEAREST).convert(img.mode)


def claymation(img: Image.Image) -> Image.Image:
    """3D clay figurine look — smooth + vivid + edge darkening."""
    out = img.filter(ImageFilter.MedianFilter(size=9))
    out = ImageEnhance.Color(out).enhance(1.6)
    out = ImageEnhance.Contrast(out).enhance(1.2)
    # Darken edges for depth
    edges = img.convert("L").filter(ImageFilter.FIND_EDGES)
    edges = edges.filter(ImageFilter.GaussianBlur(3))
    edge_arr = np.array(edges, dtype=np.float32) / 255.0
    out_arr = np.array(out, dtype=np.float32)
    for c in range(min(3, out_arr.shape[2])):
        out_arr[:, :, c] -= edge_arr * 40
    return Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8), img.mode)


# ─── Matrix / Lines / Hacker Effects ─────────────────────────────────────────

def matrix_green(img: Image.Image) -> Image.Image:
    """Green-tinted matrix rain look."""
    arr = np.array(img, dtype=np.float32)
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    arr[:, :, 0] = gray * 0.1
    arr[:, :, 1] = np.clip(gray * 1.2, 0, 255)
    arr[:, :, 2] = gray * 0.1
    # Add vertical scan lines
    h, w = arr.shape[:2]
    for x in range(0, w, 3):
        arr[:, x, 1] = np.clip(arr[:, x, 1] * 1.3, 0, 255)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


def blue_lines(img: Image.Image) -> Image.Image:
    """Blue horizontal scan lines overlay."""
    arr = np.array(img, dtype=np.float32)
    # Blue tint
    arr[:, :, 0] *= 0.4
    arr[:, :, 1] *= 0.6
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 1.3, 0, 255)
    # Horizontal lines
    h = arr.shape[0]
    for y in range(0, h, 2):
        arr[y, :, :3] *= 0.6
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


def green_lines(img: Image.Image) -> Image.Image:
    """Green vertical scan lines."""
    arr = np.array(img, dtype=np.float32)
    arr[:, :, 0] *= 0.3
    arr[:, :, 1] = np.clip(arr[:, :, 1] * 1.2, 0, 255)
    arr[:, :, 2] *= 0.3
    w = arr.shape[1]
    for x in range(0, w, 2):
        arr[:, x, :3] *= 0.5
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


def crt_monitor(img: Image.Image) -> Image.Image:
    """Old CRT monitor: scanlines + slight curve + phosphor glow."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    # Scanlines
    for y in range(0, h, 3):
        arr[y, :, :3] *= 0.7
    # Vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = h / 2, w / 2
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    max_d = np.sqrt(cx ** 2 + cy ** 2)
    vig = 1.0 - np.clip((dist / max_d - 0.5) * 1.5, 0, 1) * 0.5
    for c in range(min(3, arr.shape[2])):
        arr[:, :, c] *= vig
    # Slight green phosphor
    arr[:, :, 1] = np.clip(arr[:, :, 1] * 1.05, 0, 255)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


def hologram(img: Image.Image) -> Image.Image:
    """Holographic blue-cyan with line interference."""
    arr = np.array(img, dtype=np.float32)
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    arr[:, :, 0] = gray * 0.3
    arr[:, :, 1] = np.clip(gray * 0.8 + 40, 0, 255)
    arr[:, :, 2] = np.clip(gray * 1.1 + 30, 0, 255)
    # Interference lines
    h = arr.shape[0]
    phase = np.sin(np.linspace(0, 50, h)).reshape(h, 1) * 30
    arr[:, :, 1] = np.clip(arr[:, :, 1] + phase, 0, 255)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


def infrared(img: Image.Image) -> Image.Image:
    """Infrared photography look — swap channels, false color."""
    arr = np.array(img, dtype=np.float32)
    # Swap red and blue, boost
    r = arr[:, :, 2].copy()
    b = arr[:, :, 0].copy()
    arr[:, :, 0] = np.clip(r * 1.2, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] * 0.5, 0, 255)
    arr[:, :, 2] = np.clip(b * 0.8 + 30, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def double_exposure(img: Image.Image) -> Image.Image:
    """Double exposure — blend with inverted + shifted self."""
    arr = np.array(img, dtype=np.float32)
    inv = 255 - arr[:, :, :3]
    # Shift
    shifted = np.roll(inv, arr.shape[1] // 6, axis=1)
    out = arr.copy()
    out[:, :, :3] = np.clip(arr[:, :, :3] * 0.6 + shifted * 0.4, 0, 255)
    return Image.fromarray(out.astype(np.uint8), img.mode)


def posterize(img: Image.Image) -> Image.Image:
    """Reduce to 4 levels per channel — bold flat colors."""
    arr = np.array(img)
    arr[:, :, :3] = (arr[:, :, :3] // 64) * 64 + 32
    return Image.fromarray(arr, img.mode)


def solarize(img: Image.Image) -> Image.Image:
    """Solarize — invert pixels above threshold."""
    arr = np.array(img, dtype=np.float32)
    mask = arr[:, :, :3] > 128
    arr[:, :, :3] = np.where(mask, 255 - arr[:, :, :3], arr[:, :, :3])
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def emboss(img: Image.Image) -> Image.Image:
    """3D emboss relief."""
    return img.filter(ImageFilter.EMBOSS).convert(img.mode)


def glass_distortion(img: Image.Image) -> Image.Image:
    """Frosted glass distortion — displaces pixels randomly."""
    arr = np.array(img)
    h, w = arr.shape[:2]
    out = arr.copy()
    rng = np.random.default_rng(42)
    radius = 5
    for y in range(radius, h - radius):
        for x in range(radius, w - radius):
            dx = rng.integers(-radius, radius)
            dy = rng.integers(-radius, radius)
            out[y, x] = arr[y + dy, x + dx]
    return Image.fromarray(out, img.mode)


def glass_wet(img: Image.Image) -> Image.Image:
    """Wet glass — smooth wavy distortion like rain on a window."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    out = np.zeros_like(arr)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Sinusoidal displacement
    dx = (np.sin(yy / 8.0) * 4).astype(int)
    dy = (np.cos(xx / 10.0) * 3).astype(int)
    src_x = np.clip(xx.astype(int) + dx, 0, w - 1)
    src_y = np.clip(yy.astype(int) + dy, 0, h - 1)
    out = arr[src_y, src_x]
    # Slight blur for glass softness
    result = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)
    return result.filter(ImageFilter.GaussianBlur(1))


def glass_prism(img: Image.Image) -> Image.Image:
    """Prism glass — rainbow chromatic aberration."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    out = arr.copy()
    # Each channel gets a different angular shift
    shifts = [(-3, -2), (0, 0), (3, 2)]  # R, G, B offsets
    for c, (sx, sy) in enumerate(shifts):
        if c < arr.shape[2]:
            out[:, :, c] = np.roll(np.roll(arr[:, :, c], sx, axis=1), sy, axis=0)
    # Add slight rainbow at edges
    gradient = np.linspace(0, 1, w).reshape(1, w).astype(np.float32)
    out[:, :, 0] += gradient * 15
    out[:, :, 2] += (1 - gradient) * 15
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def motion_blur_h(img: Image.Image) -> Image.Image:
    """Horizontal motion/stretch blur."""
    kernel_size = 15
    kernel = ImageFilter.Kernel(
        size=(kernel_size, 1),
        kernel=[1] * kernel_size,
        scale=kernel_size,
    )
    return img.filter(kernel)


def motion_blur_v(img: Image.Image) -> Image.Image:
    """Vertical motion/stretch blur."""
    kernel_size = 15
    kernel = ImageFilter.Kernel(
        size=(1, kernel_size),
        kernel=[1] * kernel_size,
        scale=kernel_size,
    )
    return img.filter(kernel)


def line_stretch(img: Image.Image) -> Image.Image:
    """Stretched line blur — smears pixels along scanlines."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    out = arr.copy()
    # Stretch random rows heavily
    rng = np.random.default_rng(77)
    for _ in range(h // 4):
        y = rng.integers(0, h)
        # Take a thin column sample and stretch it across
        src_x = rng.integers(w // 4, 3 * w // 4)
        stretch_w = rng.integers(w // 6, w // 2)
        start = max(0, src_x - stretch_w // 2)
        end = min(w, src_x + stretch_w // 2)
        out[y, start:end] = arr[y, src_x]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def pixel_stretch(img: Image.Image) -> Image.Image:
    """Pixel stretch — stretches a horizontal band of pixels downward."""
    arr = np.array(img)
    h, w = arr.shape[:2]
    out = arr.copy()
    # Pick a row near the middle and stretch it down
    src_row = h // 3
    stretch_height = h // 3
    for y in range(src_row, min(h, src_row + stretch_height)):
        blend = (y - src_row) / stretch_height
        out[y] = (arr[src_row].astype(np.float32) * (1 - blend * 0.3) +
                  arr[y].astype(np.float32) * (blend * 0.3))
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def pixel_sort(img: Image.Image) -> Image.Image:
    """Pixel sorting — sort pixels by brightness in each row (glitch art)."""
    arr = np.array(img)
    h, w = arr.shape[:2]
    out = arr.copy()
    gray = np.array(img.convert("L"))
    rng = np.random.default_rng(33)
    for y in range(0, h, 2):
        # Sort a portion of each row
        start = rng.integers(0, w // 3)
        end = rng.integers(2 * w // 3, w)
        row_luma = gray[y, start:end]
        indices = np.argsort(row_luma)
        out[y, start:end] = arr[y, start:end][indices]
    return Image.fromarray(out, img.mode)


def ascii_art(img: Image.Image) -> Image.Image:
    """Convert image to ASCII art rendered back as an image."""
    from PIL import ImageDraw, ImageFont
    # Downscale for ASCII grid
    char_w, char_h = 6, 10
    cols = img.size[0] // char_w
    rows = img.size[1] // char_h
    small = img.convert("L").resize((cols, rows), Image.BILINEAR)
    arr = np.array(small)
    # ASCII chars by density
    chars = " .:-=+*#%@"
    # Create output image
    out = Image.new("RGB", img.size, (0, 0, 0))
    draw = ImageDraw.Draw(out)
    for y in range(rows):
        line = ""
        for x in range(cols):
            idx = int(arr[y, x] / 256 * len(chars))
            idx = min(idx, len(chars) - 1)
            line += chars[idx]
        draw.text((0, y * char_h), line, fill=(0, 255, 0))
    return out.convert(img.mode)


def ascii_color(img: Image.Image) -> Image.Image:
    """Colored ASCII art — uses image colors for each character."""
    from PIL import ImageDraw
    char_w, char_h = 6, 10
    cols = img.size[0] // char_w
    rows = img.size[1] // char_h
    small_gray = img.convert("L").resize((cols, rows), Image.BILINEAR)
    small_color = img.convert("RGB").resize((cols, rows), Image.BILINEAR)
    gray_arr = np.array(small_gray)
    color_arr = np.array(small_color)
    chars = " .:-=+*#%@"
    out = Image.new("RGB", img.size, (0, 0, 0))
    draw = ImageDraw.Draw(out)
    for y in range(rows):
        for x in range(cols):
            idx = min(int(gray_arr[y, x] / 256 * len(chars)), len(chars) - 1)
            r, g, b = int(color_arr[y, x, 0]), int(color_arr[y, x, 1]), int(color_arr[y, x, 2])
            draw.text((x * char_w, y * char_h), chars[idx], fill=(r, g, b))
    return out.convert(img.mode)


def cross_process(img: Image.Image) -> Image.Image:
    """Cross-processed film — shifted curves, heavy color."""
    arr = np.array(img, dtype=np.float32)
    arr[:, :, 0] = np.clip(arr[:, :, 0] ** 1.1 / (255 ** 0.1), 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] ** 0.95 * 1.1, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] ** 1.2 / (255 ** 0.2), 0, 255)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


# ─── Filter Registry ──────────────────────────────────────────────────────────

FILTERS = {
    # Instagram / Social (pilgram2)
    "clarendon": clarendon,
    "juno": juno,
    "lark": lark,
    "lofi": lofi,
    "ludwig": ludwig,
    "sierra": sierra,
    "nashville": nashville,
    "kelvin": kelvin,
    "xpro2": xpro2,
    "valencia": valencia,
    "walden": walden,
    "hudson": hudson,
    "earlybird": earlybird,
    "inkwell": inkwell,
    "moon": moon,
    "slumber": slumber,
    "perpetua": perpetua,
    "aden": aden,
    "brooklyn": brooklyn,
    "gingham": gingham,
    "mayfair": mayfair,
    "rise": rise,
    "toaster": toaster,
    # Selective blur / focus
    "iris-blur": iris_blur,
    "radial-blur": radial_blur,
    "tilt-shift": tilt_shift,
    "gradient-blur": gradient_blur,
    # Artistic
    "sketch-pencil": sketch_pencil,
    "cartoon": cartoon,
    "line-art": line_art,
    "watercolor": watercolor,
    "sepia": sepia,
    # Crazy effects
    "glitch": glitch,
    "glitch-cyan-magenta": glitch_cyan_magenta,
    "glitch-warm": glitch_warm,
    "glitch-cool": glitch_cool,
    "glitch-adaptive": glitch_adaptive,
    "thermal": thermal,
    "pixel-art": pixel_art,
    "claymation": claymation,
    "cyberpunk": cyberpunk,
    # Matrix / Lines / Hacker
    "matrix-green": matrix_green,
    "green-lines": green_lines,
    "blue-lines": blue_lines,
    "crt-monitor": crt_monitor,
    "hologram": hologram,
    "infrared": infrared,
    "double-exposure": double_exposure,
    "posterize": posterize,
    "solarize": solarize,
    "emboss": emboss,
    "cross-process": cross_process,
    # Glass
    "glass-distortion": glass_distortion,
    "glass-wet": glass_wet,
    "glass-prism": glass_prism,
    # Motion/Stretch
    "motion-blur-h": motion_blur_h,
    "motion-blur-v": motion_blur_v,
    "line-stretch": line_stretch,
    "pixel-stretch": pixel_stretch,
    "pixel-sort": pixel_sort,
    # ASCII
    "ascii-art": ascii_art,
    "ascii-color": ascii_color,
    # Custom artistic
    "warm-film": warm_film,
    "cool-tone": cool_tone,
    "grayscale": grayscale,
    "high-contrast-bw": high_contrast_bw,
    "retro-glow": retro_glow,
    "film-grain": film_grain,
    "vignette": vignette,
    "golden-hour": golden_hour,
    "moody-teal": moody_teal,
    "dreamy": dreamy,
    "faded-polaroid": faded_polaroid,
    "neon": neon,
    "sunset-vibes": sunset_vibes,
}


# Grouped for UI display
FILTER_GROUPS = {
    "SOCIAL": ["clarendon", "juno", "lark", "lofi", "ludwig", "sierra", "nashville",
               "kelvin", "xpro2", "valencia", "walden", "hudson", "earlybird",
               "inkwell", "moon", "slumber", "perpetua", "aden", "brooklyn",
               "gingham", "mayfair", "rise", "toaster"],
    "CINEMATIC": ["cyberpunk", "moody-teal", "golden-hour", "retro-glow",
                  "sunset-vibes", "cross-process", "faded-polaroid"],
    "BLUR/FOCUS": ["iris-blur", "radial-blur", "tilt-shift", "gradient-blur",
                   "motion-blur-h", "motion-blur-v", "line-stretch"],
    "GLASS": ["glass-distortion", "glass-wet", "glass-prism"],
    "ARTISTIC": ["sketch-pencil", "cartoon", "line-art", "watercolor",
                 "sepia", "dreamy", "emboss", "ascii-art", "ascii-color"],
    "CRAZY": ["glitch", "glitch-cyan-magenta", "glitch-warm", "glitch-cool",
              "glitch-adaptive", "pixel-sort", "pixel-stretch",
              "thermal", "pixel-art", "claymation", "neon",
              "double-exposure", "posterize", "solarize"],
    "MATRIX": ["matrix-green", "green-lines", "blue-lines",
               "crt-monitor", "hologram", "infrared"],
    "CLASSIC": ["warm-film", "cool-tone", "grayscale", "high-contrast-bw",
                "film-grain", "vignette"],
}


# ─── Parametric Filter Versions (adjustable params) ───────────────────────────

def _iris_blur_p(img: Image.Image, radius: float = 12.0, focus_size: float = 0.35) -> Image.Image:
    arr = np.array(img, dtype=np.float32)
    blurred = np.array(img.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32)
    h, w = arr.shape[:2]
    y, x = np.ogrid[:h, :w]
    cy, cx = h / 2, w / 2
    r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    max_r = min(h, w) * focus_size
    mask = np.clip((r - max_r) / (max_r * 0.5), 0, 1)[..., np.newaxis]
    out = arr * (1 - mask) + blurred * mask
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def _tilt_shift_p(img: Image.Image, blur_amount: float = 8.0, band_pos: float = 0.5, band_width: float = 0.2) -> Image.Image:
    arr = np.array(img, dtype=np.float32)
    blurred = np.array(img.filter(ImageFilter.GaussianBlur(blur_amount)), dtype=np.float32)
    h = arr.shape[0]
    y = np.linspace(0, 1, h).reshape(h, 1, 1)
    band_mask = 1.0 - np.clip(1.0 - np.abs(y - band_pos) / band_width, 0, 1)
    out = arr * (1 - band_mask) + blurred * band_mask
    result = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)
    return ImageEnhance.Color(result).enhance(1.2)


def _gradient_blur_p(img: Image.Image, blur_amount: float = 10.0, direction: float = 1.0) -> Image.Image:
    arr = np.array(img, dtype=np.float32)
    blurred = np.array(img.filter(ImageFilter.GaussianBlur(blur_amount)), dtype=np.float32)
    h = arr.shape[0]
    if direction >= 0:
        mask = np.linspace(0, 1, h).reshape(h, 1, 1)
    else:
        mask = np.linspace(1, 0, h).reshape(h, 1, 1)
    out = arr * (1 - mask) + blurred * mask
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)


def _film_grain_p(img: Image.Image, amount: float = 12.0) -> Image.Image:
    arr = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, amount, arr.shape[:2]).astype(np.float32)
    for c in range(min(3, arr.shape[2])):
        arr[:, :, c] = np.clip(arr[:, :, c] + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), img.mode)


def _vignette_p(img: Image.Image, strength: float = 0.7, radius: float = 0.4) -> Image.Image:
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = h / 2, w / 2
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    max_dist = np.sqrt(cx ** 2 + cy ** 2)
    v = 1.0 - np.clip((dist / max_dist - radius) * (1.0 / (1.0 - radius)), 0, 1) * strength
    for c in range(min(3, arr.shape[2])):
        arr[:, :, c] *= v
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


def _glitch_p(img: Image.Image, shift: float = 10.0, bands: float = 15.0) -> Image.Image:
    arr = np.array(img)
    h, w = arr.shape[:2]
    out = arr.copy()
    s = int(shift)
    if s > 0 and s < w:
        out[:, s:, 0] = arr[:, :-s, 0]
        out[:, :-s, 2] = arr[:, s:, 2]
    rng = np.random.default_rng(42)
    for _ in range(int(bands)):
        y = rng.integers(0, h)
        band = rng.integers(2, 8)
        offset = rng.integers(-int(shift * 2), int(shift * 2))
        out[y:y+band] = np.roll(out[y:y+band], offset, axis=1)
    return Image.fromarray(out, img.mode)


def _cyberpunk_p(img: Image.Image, contrast: float = 1.3, saturation: float = 1.4, teal: float = 20.0, magenta: float = 25.0) -> Image.Image:
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(saturation)
    arr = np.array(img, dtype=np.float32)
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    shadow_mask = (luma < 100).astype(np.float32)
    highlight_mask = (luma > 160).astype(np.float32)
    arr[:, :, 1] += shadow_mask * teal
    arr[:, :, 2] += shadow_mask * (teal * 1.5)
    arr[:, :, 0] += highlight_mask * magenta
    arr[:, :, 2] += highlight_mask * (magenta * 0.6)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), img.mode)


def _pixel_art_p(img: Image.Image, block_size: float = 8.0, colors: float = 16.0) -> Image.Image:
    bs = max(2, int(block_size))
    nc = max(2, int(colors))
    rgb = img.convert("RGB")
    small = rgb.resize((rgb.size[0] // bs, rgb.size[1] // bs), Image.BILINEAR)
    small = small.quantize(colors=nc, method=Image.Quantize.MEDIANCUT).convert("RGB")
    return small.resize(img.size, Image.NEAREST).convert(img.mode)


# Parameter definitions: {filter_name: {param_name: (min, max, default, label)}}
FILTER_PARAMS = {
    # Blur/Focus
    "iris-blur": {"radius": (1, 30, 12, "Blur Radius"), "focus_size": (0.1, 0.8, 0.35, "Focus Size")},
    "tilt-shift": {"blur_amount": (1, 20, 8, "Blur Amount"), "band_pos": (0.2, 0.8, 0.5, "Band Position"), "band_width": (0.05, 0.5, 0.2, "Band Width")},
    "gradient-blur": {"blur_amount": (1, 20, 10, "Blur Amount"), "direction": (-1, 1, 1, "Direction")},
    "radial-blur": {"strength": (1, 5, 3, "Strength")},
    # Artistic
    "film-grain": {"amount": (1, 40, 12, "Grain Amount")},
    "vignette": {"strength": (0.1, 1.0, 0.7, "Strength"), "radius": (0.1, 0.8, 0.4, "Radius")},
    "sketch-pencil": {"blur_size": (5, 41, 21, "Softness")},
    "cartoon": {"colors": (4, 24, 12, "Colors"), "edge_strength": (0.5, 3.0, 2.0, "Edge Strength")},
    "watercolor": {"passes": (1, 5, 3, "Smoothness"), "color_boost": (0.8, 2.0, 1.4, "Color Boost")},
    # Crazy
    "glitch": {"shift": (2, 50, 10, "RGB Shift"), "bands": (1, 40, 15, "Glitch Bands")},
    "pixel-art": {"block_size": (2, 20, 8, "Block Size"), "colors": (2, 32, 16, "Colors")},
    "thermal": {"contrast": (0.5, 2.0, 1.0, "Contrast")},
    "claymation": {"smoothness": (3, 15, 9, "Smoothness"), "color_boost": (1.0, 2.5, 1.6, "Color Boost")},
    # Matrix/Lines
    "matrix-green": {"brightness": (0.5, 2.0, 1.2, "Green Glow"), "line_spacing": (2, 6, 3, "Line Gap")},
    "green-lines": {"tint": (0.5, 2.0, 1.2, "Green Tint"), "line_spacing": (2, 6, 2, "Line Gap")},
    "blue-lines": {"tint": (0.5, 2.0, 1.3, "Blue Tint"), "line_spacing": (2, 6, 2, "Line Gap")},
    "crt-monitor": {"scanline_gap": (2, 6, 3, "Scanline Gap"), "vignette": (0.2, 0.8, 0.5, "Vignette")},
    "hologram": {"interference": (10, 80, 50, "Interference"), "cyan": (0.5, 1.5, 1.1, "Cyan Boost")},
    # Cinematic
    "cyberpunk": {"contrast": (0.5, 2.0, 1.3, "Contrast"), "saturation": (0.5, 2.5, 1.4, "Saturation"), "teal": (0, 50, 20, "Teal"), "magenta": (0, 50, 25, "Magenta")},
    "moody-teal": {"contrast": (0.8, 1.5, 1.15, "Contrast"), "teal": (5, 40, 20, "Teal"), "orange": (5, 30, 15, "Orange")},
    "golden-hour": {"warmth": (0.8, 1.5, 1.15, "Warmth"), "brightness": (0.9, 1.2, 1.05, "Brightness")},
    "retro-glow": {"warmth": (0.5, 1.5, 1.1, "Warmth"), "leak": (20, 80, 60, "Light Leak")},
    "sunset-vibes": {"red_push": (10, 50, 30, "Red Push"), "blue_push": (5, 40, 20, "Blue Push")},
    # Classic
    "warm-film": {"red": (0.9, 1.3, 1.08, "Red Boost"), "blue": (0.7, 1.0, 0.9, "Blue Cut")},
    "cool-tone": {"blue": (0.9, 1.4, 1.12, "Blue Boost"), "red": (0.7, 1.0, 0.92, "Red Cut")},
    # Misc
    "dreamy": {"blur_size": (3, 15, 8, "Glow Radius"), "desat": (0.3, 1.0, 0.7, "Desaturation")},
    "neon": {"saturation": (1.0, 3.0, 2.0, "Saturation"), "edge_glow": (0.1, 0.5, 0.3, "Edge Glow")},
    "posterize": {"levels": (2, 8, 4, "Levels")},
    "double-exposure": {"blend": (0.2, 0.8, 0.4, "Blend"), "shift": (0.05, 0.3, 0.16, "Shift")},
    "infrared": {"red_boost": (0.8, 2.0, 1.2, "Red Boost"), "green_cut": (0.2, 0.8, 0.5, "Green Cut")},
    "sepia": {"strength": (0.5, 1.5, 1.0, "Strength")},
    "cross-process": {"red_curve": (0.8, 1.3, 1.1, "Red Curve"), "green_curve": (0.8, 1.3, 1.1, "Green Curve")},
    "emboss": {"strength": (0.5, 2.0, 1.0, "Strength")},
    "solarize": {"threshold": (64, 200, 128, "Threshold")},
    "faded-polaroid": {"contrast": (0.5, 1.0, 0.8, "Contrast"), "lift": (10, 60, 30, "Black Lift")},
}

# Parametric function registry — all filters with adjustable params
def _make_param_fn(name):
    """Generic parametric wrapper: applies base filter then the intensity slider handles blending."""
    base = FILTERS[name]
    return lambda img, **kw: base(img)

PARAM_FILTERS = {
    "iris-blur": _iris_blur_p,
    "tilt-shift": _tilt_shift_p,
    "gradient-blur": _gradient_blur_p,
    "film-grain": _film_grain_p,
    "vignette": _vignette_p,
    "glitch": _glitch_p,
    "cyberpunk": _cyberpunk_p,
    "pixel-art": _pixel_art_p,
}


# Generate parametric versions for all remaining filters
def _generic_param(base_fn, params_spec):
    """For filters without a custom parametric version, apply base + use intensity for control."""
    def fn(img, **kwargs):
        return base_fn(img)
    return fn

# Fill in missing parametric filters with their base version
for _name in FILTER_PARAMS:
    if _name not in PARAM_FILTERS and _name in FILTERS:
        PARAM_FILTERS[_name] = _generic_param(FILTERS[_name], FILTER_PARAMS[_name])


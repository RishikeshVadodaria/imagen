"""imagen — Terminal image editor TUI (Textual-based)."""

import sys
from pathlib import Path

from PIL import Image
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static, Label
from textual.widget import Widget

from imagen.core.loader import load_image, save_image
from imagen.core import adjust, transform, filters


class ImageCanvas(Static):
    """Displays the image path and dimensions (actual rendering depends on terminal)."""

    def __init__(self, img: Image.Image, path: str):
        super().__init__()
        self._img = img
        self._path = path

    def render(self) -> str:
        w, h = self._img.size
        return f"[bold]{Path(self._path).name}[/bold]  {w}×{h}  ({self._img.mode})"


class ImagenApp(App):
    CSS = """
    Screen { layout: horizontal; }
    #sidebar { width: 28; border-right: solid $primary; padding: 1; }
    #sidebar Button { width: 100%; margin-bottom: 1; }
    #main { width: 1fr; padding: 1; }
    #info { dock: bottom; height: 3; padding: 0 1; }
    .section-label { text-style: bold; margin-bottom: 1; }
    """

    BINDINGS = [
        Binding("ctrl+s", "save", "Save"),
        Binding("ctrl+z", "undo", "Undo"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, image_path: str):
        super().__init__()
        self.image_path = image_path
        self.img = load_image(image_path)
        self.history: list[Image.Image] = []

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal():
            with Vertical(id="sidebar"):
                yield Label("— Adjust —", classes="section-label")
                yield Button("Brightness +", id="bright_up")
                yield Button("Brightness -", id="bright_down")
                yield Button("Contrast +", id="contrast_up")
                yield Button("Contrast -", id="contrast_down")
                yield Button("Saturation +", id="sat_up")
                yield Button("Saturation -", id="sat_down")
                yield Button("Sharpen", id="sharpen")
                yield Button("Blur", id="blur")
                yield Label("— Transform —", classes="section-label")
                yield Button("Rotate 90°", id="rotate")
                yield Button("Flip H", id="flip_h")
                yield Button("Flip V", id="flip_v")
                yield Label("— Filters —", classes="section-label")
                yield Button("Warm Film", id="f_warm")
                yield Button("Cool Tone", id="f_cool")
                yield Button("Grayscale", id="f_gray")
                yield Button("Hi-Con B&W", id="f_bw")
            with Vertical(id="main"):
                yield ImageCanvas(self.img, self.image_path)
                yield Static(id="info")
        yield Footer()

    def _push_history(self):
        self.history.append(self.img.copy())
        if len(self.history) > 20:
            self.history.pop(0)

    def _apply(self, new_img: Image.Image, desc: str):
        self._push_history()
        self.img = new_img
        self.query_one(ImageCanvas).update(
            f"[bold]{Path(self.image_path).name}[/bold]  {self.img.size[0]}×{self.img.size[1]}  ({self.img.mode})"
        )
        self.query_one("#info", Static).update(f"Applied: {desc}")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        actions = {
            "bright_up": lambda: (adjust.brightness(self.img, 1.1), "brightness +10%"),
            "bright_down": lambda: (adjust.brightness(self.img, 0.9), "brightness -10%"),
            "contrast_up": lambda: (adjust.contrast(self.img, 1.1), "contrast +10%"),
            "contrast_down": lambda: (adjust.contrast(self.img, 0.9), "contrast -10%"),
            "sat_up": lambda: (adjust.saturation(self.img, 1.15), "saturation +15%"),
            "sat_down": lambda: (adjust.saturation(self.img, 0.85), "saturation -15%"),
            "sharpen": lambda: (adjust.sharpness(self.img, 1.5), "sharpen"),
            "blur": lambda: (adjust.blur(self.img, 2.0), "blur"),
            "rotate": lambda: (transform.rotate(self.img, 90), "rotate 90°"),
            "flip_h": lambda: (transform.flip_horizontal(self.img), "flip horizontal"),
            "flip_v": lambda: (transform.flip_vertical(self.img), "flip vertical"),
            "f_warm": lambda: (filters.warm_film(self.img), "warm film"),
            "f_cool": lambda: (filters.cool_tone(self.img), "cool tone"),
            "f_gray": lambda: (filters.grayscale(self.img), "grayscale"),
            "f_bw": lambda: (filters.high_contrast_bw(self.img), "high contrast B&W"),
        }
        btn_id = event.button.id
        if btn_id in actions:
            new_img, desc = actions[btn_id]()
            self._apply(new_img, desc)

    def action_save(self):
        out = Path(self.image_path).stem + "_edited" + Path(self.image_path).suffix
        save_image(self.img, out)
        self.query_one("#info", Static).update(f"Saved → {out}")

    def action_undo(self):
        if self.history:
            self.img = self.history.pop()
            self.query_one(ImageCanvas).update(
                f"[bold]{Path(self.image_path).name}[/bold]  {self.img.size[0]}×{self.img.size[1]}  ({self.img.mode})"
            )
            self.query_one("#info", Static).update("Undo")
        else:
            self.query_one("#info", Static).update("Nothing to undo")


def main():
    if len(sys.argv) < 2:
        print("Usage: imagen <image-path>")
        sys.exit(1)
    path = sys.argv[1]
    if not Path(path).exists():
        print(f"File not found: {path}")
        sys.exit(1)
    app = ImagenApp(path)
    app.run()


if __name__ == "__main__":
    main()

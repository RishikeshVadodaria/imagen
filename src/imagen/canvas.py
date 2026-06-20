"""imagen Canvas — HUD-style multi-image artboard editor."""

import sys
import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from PIL import Image, ImageTk

from imagen.core.loader import load_image, save_image
from imagen.core.filters import FILTERS

# HUD Palette — dark military/industrial
BG = "#0d0d0d"
PANEL = "#141414"
PANEL_BORDER = "#2a2a2a"
ACCENT = "#cc3333"
ACCENT_DIM = "#882222"
WARM = "#cc7733"
TEXT = "#e8e8e8"
TEXT_DIM = "#666666"
BRACKET = "#888888"
CANVAS_BG = "#0a0a0a"
BTN_BG = "#1a1a1a"
BTN_HOVER = "#cc3333"
FONT = "Consolas"
FONT_ALT = "Courier"

TEMPLATES = {
    "Instagram Post (1:1)": (1080, 1080),
    "Instagram Story (9:16)": (1080, 1920),
    "Instagram Reel (9:16)": (1080, 1920),
    "Instagram Landscape": (1080, 566),
    "TikTok (9:16)": (1080, 1920),
    "Facebook Post (4:5)": (1080, 1350),
    "Facebook Cover": (1640, 624),
    "Twitter/X (16:9)": (1600, 900),
    "YouTube Thumb (16:9)": (1280, 720),
    "Pinterest (2:3)": (1000, 1500),
    "LinkedIn (1.91:1)": (1200, 628),
    "Desktop 1080p": (1920, 1080),
    "Phone Wallpaper": (1170, 2532),
    "Custom...": (0, 0),
}


class CanvasImage:
    """An image placed on the artboard."""

    def __init__(self, img: Image.Image, x: int = 0, y: int = 0, name: str = ""):
        self._source = img.copy()  # pristine, never mutated
        self.original = img.copy()  # current working version (filter applied)
        self.x = x
        self.y = y
        self.name = name
        self.scale = 1.0
        self.rotation = 0
        self.selected = False
        self.crop_box: tuple[int, int, int, int] | None = None
        self._photo = None
        self._cache = None
        self._dirty = True

    def invalidate(self):
        self._dirty = True
        self._cache = None

    @property
    def display_img(self) -> Image.Image:
        if self._cache and not self._dirty:
            return self._cache
        out = self.original.copy()
        if self.crop_box:
            out = out.crop(self.crop_box)
        if self.rotation:
            out = out.rotate(self.rotation, expand=True, resample=Image.BICUBIC)
        w = max(1, int(out.size[0] * self.scale))
        h = max(1, int(out.size[1] * self.scale))
        out = out.resize((w, h), Image.LANCZOS)
        self._cache = out
        self._dirty = False
        return out

    @property
    def width(self):
        return self.display_img.size[0]

    @property
    def height(self):
        return self.display_img.size[1]

    def contains(self, px: int, py: int) -> bool:
        d = self.display_img
        return self.x <= px < self.x + d.size[0] and self.y <= py < self.y + d.size[1]


class HudButton(tk.Frame):
    """HUD-styled button with bracket accents."""

    def __init__(self, parent, text, command=None, **kw):
        super().__init__(parent, bg=PANEL)
        self._cmd = command
        self._lbl = tk.Label(
            self, text=f"[  {text}  ]", font=(FONT, 11, "bold"),
            fg=TEXT, bg=BTN_BG, cursor="hand2", padx=8, pady=4,
            highlightbackground=PANEL_BORDER, highlightthickness=1,
        )
        self._lbl.pack(fill=tk.X, padx=2, pady=1)
        self._lbl.bind("<Enter>", lambda e: self._lbl.config(bg=BTN_HOVER, fg="#ffffff"))
        self._lbl.bind("<Leave>", lambda e: self._lbl.config(bg=BTN_BG, fg=TEXT))
        self._lbl.bind("<Button-1>", lambda e: self._cmd() if self._cmd else None)


class ImagenCanvas:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("imagen canvas")
        self.root.configure(bg=BG)
        self.root.geometry("1500x950")

        self.artboard_w = 1080
        self.artboard_h = 1080
        self.images: list[CanvasImage] = []
        self.selected: CanvasImage | None = None
        self.zoom = 0.5
        self.drag_data = {"x": 0, "y": 0, "dragging": False}
        self.crop_mode = False
        self.crop_start = None
        self._offset = (0, 0)
        self._photo_refs = []
        self._drag_scheduled = False
        self._resize_handle = None

        # Activity log window
        self.log_win = tk.Toplevel(self.root)
        self.log_win.title("░▒▓ imagen log ▓▒░")
        self.log_win.geometry("500x400+50+50")
        self.log_win.configure(bg="#0a0a0a")
        self.log_win.protocol("WM_DELETE_WINDOW", lambda: None)  # prevent closing
        log_header = tk.Label(self.log_win, text="[  ACTIVITY LOG  ]", font=(FONT, 12, "bold"),
                              fg=ACCENT, bg="#0a0a0a")
        log_header.pack(pady=(8, 4))
        self.log_text = tk.Text(self.log_win, bg="#0a0a0a", fg="#88cc88", font=(FONT, 10),
                                insertbackground="#88cc88", highlightthickness=0,
                                borderwidth=0, state=tk.DISABLED, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        self._log("SESSION STARTED")

        self._build_ui()
        self._bind_events()

    def _build_ui(self):
        # ─── Top HUD bar ───
        top = tk.Frame(self.root, bg=BG, height=50)
        top.pack(side=tk.TOP, fill=tk.X)
        top.pack_propagate(False)

        tk.Label(top, text="▐", fg=ACCENT, bg=BG, font=(FONT, 18)).pack(side=tk.LEFT, padx=(12, 0))
        tk.Label(top, text="IMAGEN CANVAS", fg=TEXT, bg=BG,
                 font=(FONT, 18, "bold")).pack(side=tk.LEFT, padx=(4, 20))

        # Artboard info badges
        self.badge_size = tk.Label(top, text="[  1080 × 1080  ]", fg=WARM, bg=BG, font=(FONT, 12, "bold"))
        self.badge_size.pack(side=tk.LEFT, padx=10)
        self.badge_layers = tk.Label(top, text="[  Layers: 0  ]", fg=BRACKET, bg=BG, font=(FONT, 12))
        self.badge_layers.pack(side=tk.LEFT, padx=10)
        self.badge_zoom = tk.Label(top, text="[  Zoom: 50%  ]", fg=BRACKET, bg=BG, font=(FONT, 12))
        self.badge_zoom.pack(side=tk.LEFT, padx=10)

        # Dot accents (decorative)
        dots = "■  ■  ■    ■ ■    ■  ■  ■  ■    ■ ■"
        tk.Label(top, text=dots, fg=ACCENT_DIM, bg=BG, font=(FONT, 8)).pack(side=tk.RIGHT, padx=12)

        # ─── Main layout ───
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)

        # Left panel
        left = tk.Frame(main, bg=PANEL, width=185, highlightbackground=PANEL_BORDER, highlightthickness=1)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 4))
        left.pack_propagate(False)

        self._section(left, "ARTBOARD")
        self.template_var = tk.StringVar(value="Instagram Post (1:1)")
        menu = tk.OptionMenu(left, self.template_var, *TEMPLATES.keys(), command=self._on_template)
        menu.config(font=(FONT, 10), bg=BTN_BG, fg=TEXT, highlightthickness=0,
                    activebackground=ACCENT, width=18, anchor=tk.W)
        menu["menu"].config(bg=PANEL, fg=TEXT, font=(FONT, 10), activebackground=ACCENT)
        menu.pack(padx=6, pady=4)

        self._section(left, "IMAGES")
        HudButton(left, "ADD IMAGES", self._add_image).pack(pady=2, padx=4)
        HudButton(left, "PASTE", self._paste_image).pack(pady=2, padx=4)
        HudButton(left, "SELECT ALL", self._select_all).pack(pady=2, padx=4)
        HudButton(left, "DESELECT", self._deselect_all).pack(pady=2, padx=4)
        HudButton(left, "REMOVE", self._remove_selected).pack(pady=2, padx=4)
        HudButton(left, "▲ FORWARD", self._bring_forward).pack(pady=2, padx=4)
        HudButton(left, "▼ BACKWARD", self._send_backward).pack(pady=2, padx=4)

        self._section(left, "TRANSFORM")
        HudButton(left, "SCALE +", lambda: self._scale_sel(1.1)).pack(pady=2, padx=4)
        HudButton(left, "SCALE -", lambda: self._scale_sel(0.9)).pack(pady=2, padx=4)
        HudButton(left, "ROTATE 90°", self._rotate_sel).pack(pady=2, padx=4)
        HudButton(left, "FIT", self._fit_sel).pack(pady=2, padx=4)
        HudButton(left, "FILL", self._fill_sel).pack(pady=2, padx=4)

        self._section(left, "CROP")
        HudButton(left, "✂ CROP MODE", self._toggle_crop).pack(pady=2, padx=4)
        HudButton(left, "RESET CROP", self._reset_crop).pack(pady=2, padx=4)

        self._section(left, "ALIGN")
        HudButton(left, "← ALIGN LEFT", lambda: self._align("left")).pack(pady=2, padx=4)
        HudButton(left, "→ ALIGN RIGHT", lambda: self._align("right")).pack(pady=2, padx=4)
        HudButton(left, "↑ ALIGN TOP", lambda: self._align("top")).pack(pady=2, padx=4)
        HudButton(left, "↓ ALIGN BOTTOM", lambda: self._align("bottom")).pack(pady=2, padx=4)
        HudButton(left, "⊕ CENTER", lambda: self._align("center")).pack(pady=2, padx=4)
        HudButton(left, "▦ SNAP TO PIXEL", self._snap_to_pixel).pack(pady=2, padx=4)

        self._section(left, "EXPORT")
        HudButton(left, "EXPORT ▶", self._export).pack(pady=2, padx=4)

        # Right panel — filters
        right = tk.Frame(main, bg=PANEL, width=170, highlightbackground=PANEL_BORDER, highlightthickness=1)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(4, 0))
        right.pack_propagate(False)

        self._section(right, "FILTERS")

        # Scrollable filter list
        rc = tk.Canvas(right, bg=PANEL, highlightthickness=0)
        rsb = tk.Scrollbar(right, orient=tk.VERTICAL, command=rc.yview,
                           bg=PANEL, troughcolor=BG, activebackground=ACCENT)
        ri = tk.Frame(rc, bg=PANEL)
        ri.bind("<Configure>", lambda e: rc.configure(scrollregion=rc.bbox("all")))
        rc.create_window((0, 0), window=ri, anchor=tk.NW)
        rc.configure(yscrollcommand=rsb.set)
        rc.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        rsb.pack(side=tk.RIGHT, fill=tk.Y)
        ri.bind("<Enter>", lambda e: (rc.bind_all("<Button-4>", lambda ev: rc.yview_scroll(-2, "units")),
                                       rc.bind_all("<Button-5>", lambda ev: rc.yview_scroll(2, "units"))))
        ri.bind("<Leave>", lambda e: (rc.unbind_all("<Button-4>"), rc.unbind_all("<Button-5>")))

        for name, fn in FILTERS.items():
            HudButton(ri, name.upper(), lambda f=fn, n=name: self._apply_filter(f, n)).pack(pady=1, padx=2)

        # Center canvas
        canvas_frame = tk.Frame(main, bg=PANEL_BORDER, bd=1)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(canvas_frame, bg=CANVAS_BG, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        # ─── Bottom status ───
        bottom = tk.Frame(self.root, bg=BG, height=28)
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        bottom.pack_propagate(False)
        self.status = tk.Label(bottom, text="[  READY  ]", font=(FONT, 11), fg=WARM, bg=BG, anchor=tk.W)
        self.status.pack(side=tk.LEFT, padx=12)

    def _section(self, parent, text):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill=tk.X, padx=6, pady=(12, 4))
        tk.Label(f, text="[", fg=BRACKET, bg=PANEL, font=(FONT, 10)).pack(side=tk.LEFT)
        tk.Label(f, text=f"  {text}  ", fg=ACCENT, bg=PANEL, font=(FONT, 11, "bold")).pack(side=tk.LEFT)
        tk.Label(f, text="]", fg=BRACKET, bg=PANEL, font=(FONT, 10)).pack(side=tk.LEFT)

    def _bind_events(self):
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Motion>", self._on_motion)
        self.root.bind("<Delete>", lambda e: self._remove_selected())
        self.root.bind("<Control-z>", lambda e: self._undo_last())
        self.root.bind("<Control-e>", lambda e: self._export())
        self.root.bind("<Control-v>", lambda e: self._paste_image())
        self.root.bind("<Control-a>", lambda e: self._select_all())
        self.root.bind("<Control-d>", lambda e: self._deselect_all())
        self.root.bind("<Control-plus>", lambda e: self._zoom_change(1.1))
        self.root.bind("<Control-minus>", lambda e: self._zoom_change(0.9))

    def _on_motion(self, event):
        """Change cursor when hovering resize handles."""
        if self.selected and self.selected.selected:
            handle = self._hit_handle(self.selected, event.x, event.y)
            cursors = {
                "nw": "top_left_corner", "se": "bottom_right_corner",
                "ne": "top_right_corner", "sw": "bottom_left_corner",
                "n": "top_side", "s": "bottom_side",
                "w": "left_side", "e": "right_side",
            }
            if handle:
                self.canvas.config(cursor=cursors.get(handle, "arrow"))
            else:
                self.canvas.config(cursor="arrow")
        else:
            self.canvas.config(cursor="arrow")

    def _on_template(self, *_):
        name = self.template_var.get()
        if name == "Custom...":
            self._custom_artboard()
            return
        w, h = TEMPLATES[name]
        self.artboard_w, self.artboard_h = w, h
        self._auto_zoom()
        self._render()
        self._msg(f"ARTBOARD: {name}  ({w}×{h})")
        self._log(f"TEMPLATE: {name} ({w}×{h})")

    def _custom_artboard(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Custom Size")
        dlg.geometry("300x140")
        dlg.configure(bg=PANEL)
        tk.Label(dlg, text="Width:", fg=TEXT, bg=PANEL, font=(FONT, 11)).grid(row=0, column=0, padx=12, pady=10)
        w_e = tk.Entry(dlg, width=10, font=(FONT, 11), bg=BTN_BG, fg=TEXT, insertbackground=TEXT)
        w_e.grid(row=0, column=1)
        w_e.insert(0, "1080")
        tk.Label(dlg, text="Height:", fg=TEXT, bg=PANEL, font=(FONT, 11)).grid(row=1, column=0, padx=12, pady=10)
        h_e = tk.Entry(dlg, width=10, font=(FONT, 11), bg=BTN_BG, fg=TEXT, insertbackground=TEXT)
        h_e.grid(row=1, column=1)
        h_e.insert(0, "1080")

        def apply():
            try:
                self.artboard_w = int(w_e.get())
                self.artboard_h = int(h_e.get())
                self._auto_zoom()
                self._render()
                self._msg(f"CUSTOM: {self.artboard_w}×{self.artboard_h}")
            except ValueError:
                pass
            dlg.destroy()

        tk.Button(dlg, text="[  APPLY  ]", command=apply, bg=ACCENT, fg=TEXT, font=(FONT, 11, "bold"),
                  relief=tk.FLAT).grid(row=2, column=0, columnspan=2, pady=12)

    def _auto_zoom(self):
        self.root.update_idletasks()
        cw = self.canvas.winfo_width() or 900
        ch = self.canvas.winfo_height() or 600
        self.zoom = min(cw / self.artboard_w, ch / self.artboard_h) * 0.85
        self._update_badges()

    def _zoom_change(self, factor):
        self.zoom = max(0.1, min(3.0, self.zoom * factor))
        self._update_badges()
        self._render()

    def _update_badges(self):
        self.badge_size.config(text=f"[  {self.artboard_w} × {self.artboard_h}  ]")
        self.badge_layers.config(text=f"[  Layers: {len(self.images)}  ]")
        self.badge_zoom.config(text=f"[  Zoom: {int(self.zoom * 100)}%  ]")

    def _render(self):
        self.canvas.delete("all")
        cw = self.canvas.winfo_width() or 900
        ch = self.canvas.winfo_height() or 600
        aw = int(self.artboard_w * self.zoom)
        ah = int(self.artboard_h * self.zoom)
        ox = (cw - aw) // 2
        oy = (ch - ah) // 2
        self._offset = (ox, oy)

        # Shadow + artboard
        self.canvas.create_rectangle(ox + 4, oy + 4, ox + aw + 4, oy + ah + 4, fill="#050505", outline="")
        self.canvas.create_rectangle(ox, oy, ox + aw, oy + ah, fill="#ffffff", outline=ACCENT, width=2)

        # Images (use BILINEAR for speed on canvas preview)
        self._photo_refs = []
        for ci in self.images:
            disp = ci.display_img
            dw = max(1, int(disp.size[0] * self.zoom))
            dh = max(1, int(disp.size[1] * self.zoom))
            scaled = disp.resize((dw, dh), Image.BILINEAR)
            photo = ImageTk.PhotoImage(scaled)
            self._photo_refs.append(photo)
            sx = ox + int(ci.x * self.zoom)
            sy = oy + int(ci.y * self.zoom)
            self.canvas.create_image(sx, sy, image=photo, anchor=tk.NW)

            # Selection: edges + corner handles
            if ci.selected:
                ex, ey = sx + dw, sy + dh
                # Border
                self.canvas.create_rectangle(sx, sy, ex, ey, outline=ACCENT, width=2)
                # Corner handles (small squares)
                hs = 5  # handle size
                for hx, hy in [(sx, sy), (ex, sy), (sx, ey), (ex, ey)]:
                    self.canvas.create_rectangle(hx - hs, hy - hs, hx + hs, hy + hs,
                                                 fill=ACCENT, outline="#ffffff", width=1)
                # Edge midpoint handles
                mx, my = (sx + ex) // 2, (sy + ey) // 2
                for hx, hy in [(mx, sy), (mx, ey), (sx, my), (ex, my)]:
                    self.canvas.create_rectangle(hx - 4, hy - 4, hx + 4, hy + 4,
                                                 fill=WARM, outline="#ffffff", width=1)

        self.canvas.create_rectangle(ox, oy, ox + aw, oy + ah, fill="", outline=PANEL_BORDER, width=1)
        self._update_badges()

    def _canvas_to_artboard(self, cx, cy) -> tuple[int, int]:
        ox, oy = self._offset
        return int((cx - ox) / self.zoom), int((cy - oy) / self.zoom)

    def _hit_handle(self, ci: CanvasImage, cx: int, cy: int):
        """Check if canvas coords hit a resize handle. Returns handle name or None."""
        ox, oy = self._offset
        sx = ox + int(ci.x * self.zoom)
        sy = oy + int(ci.y * self.zoom)
        d = ci.display_img
        dw = int(d.size[0] * self.zoom)
        dh = int(d.size[1] * self.zoom)
        ex, ey = sx + dw, sy + dh
        mx, my = (sx + ex) // 2, (sy + ey) // 2
        ht = 8  # hit tolerance
        handles = {
            "nw": (sx, sy), "ne": (ex, sy), "sw": (sx, ey), "se": (ex, ey),
            "n": (mx, sy), "s": (mx, ey), "w": (sx, my), "e": (ex, my),
        }
        for name, (hx, hy) in handles.items():
            if abs(cx - hx) <= ht and abs(cy - hy) <= ht:
                return name
        return None

    def _on_click(self, event):
        ax, ay = self._canvas_to_artboard(event.x, event.y)
        if self.crop_mode and self.selected:
            self.crop_start = (ax - self.selected.x, ay - self.selected.y)
            return

        # Check if clicking a resize handle on selected image
        self._resize_handle = None
        if self.selected and self.selected.selected:
            handle = self._hit_handle(self.selected, event.x, event.y)
            if handle:
                self._resize_handle = handle
                self._resize_start = (event.x, event.y)
                self._resize_orig_scale = self.selected.scale
                self._resize_orig_x = self.selected.x
                self._resize_orig_y = self.selected.y
                return

        clicked = None
        for ci in reversed(self.images):
            if ci.contains(ax, ay):
                clicked = ci
                break
        # Shift+click for multi-select
        shift = event.state & 0x1
        if not shift:
            for ci in self.images:
                ci.selected = False
        if clicked:
            clicked.selected = True
            self.selected = clicked
            self._log(f"CLICK: selected '{clicked.name}' at ({ax},{ay})")
        else:
            if not shift:
                self.selected = None
            self._log(f"CLICK: empty area ({ax},{ay})")
        self.drag_data = {"x": ax, "y": ay, "dragging": True}
        self._render()

    def _on_drag(self, event):
        # Handle resize drag
        if self._resize_handle and self.selected:
            dx = event.x - self._resize_start[0]
            dy = event.y - self._resize_start[1]
            ci = self.selected
            handle = self._resize_handle
            # Simple: scale ratio = new distance from anchor / original distance
            # Use the dominant axis based on handle
            if handle in ("se", "ne", "sw", "nw"):
                delta = (dx + dy) / 2 if handle == "se" else \
                        (dx - dy) / 2 if handle == "ne" else \
                        (-dx + dy) / 2 if handle == "sw" else \
                        (-dx - dy) / 2
                ratio = 1.0 + delta / 300.0
            elif handle in ("e", "w"):
                sign = 1 if handle == "e" else -1
                ratio = 1.0 + (sign * dx) / 300.0
            else:  # n, s
                sign = 1 if handle == "s" else -1
                ratio = 1.0 + (sign * dy) / 300.0

            new_scale = max(0.05, min(10.0, self._resize_orig_scale * ratio))
            ci.scale = new_scale
            ci.invalidate()

            # Anchor: keep opposite corner fixed
            src_w = ci._source.size[0]
            src_h = ci._source.size[1]
            if ci.crop_box:
                src_w = ci.crop_box[2] - ci.crop_box[0]
                src_h = ci.crop_box[3] - ci.crop_box[1]
            new_w = int(src_w * new_scale)
            new_h = int(src_h * new_scale)
            old_w = int(src_w * self._resize_orig_scale)
            old_h = int(src_h * self._resize_orig_scale)

            if "w" in handle:
                ci.x = self._resize_orig_x + (old_w - new_w)
            if "n" in handle:
                ci.y = self._resize_orig_y + (old_h - new_h)

            if not self._drag_scheduled:
                self._drag_scheduled = True
                self.root.after(16, self._drag_render)  # ~60fps
            return

        if not self.drag_data["dragging"]:
            return
        ax, ay = self._canvas_to_artboard(event.x, event.y)
        if self.crop_mode and self.selected:
            self._render()
            ox, oy = self._offset
            sx = ox + int((self.selected.x + self.crop_start[0]) * self.zoom)
            sy = oy + int((self.selected.y + self.crop_start[1]) * self.zoom)
            self.canvas.create_rectangle(sx, sy, event.x, event.y, outline=WARM, width=2, dash=(4, 4))
            return
        # Move all selected images together
        dx = ax - self.drag_data["x"]
        dy = ay - self.drag_data["y"]
        selected_images = [ci for ci in self.images if ci.selected]
        if selected_images:
            for ci in selected_images:
                ci.x += dx
                ci.y += dy
        self.drag_data["x"] = ax
        self.drag_data["y"] = ay
        # Throttle render to ~60fps
        if not self._drag_scheduled:
            self._drag_scheduled = True
            self.root.after(16, self._drag_render)

    def _drag_render(self):
        self._drag_scheduled = False
        self._render()

    def _on_release(self, event):
        if self._resize_handle:
            self._resize_handle = None
            self._log(f"RESIZE: '{self.selected.name}' scale={int(self.selected.scale*100)}%")
            self._msg(f"RESIZED: {int(self.selected.scale*100)}%")
            return
        if self.crop_mode and self.selected and self.crop_start:
            ax, ay = self._canvas_to_artboard(event.x, event.y)
            rx, ry = ax - self.selected.x, ay - self.selected.y
            x1, y1 = self.crop_start
            x2, y2 = rx, ry
            left = max(0, int(min(x1, x2) / self.selected.scale))
            top = max(0, int(min(y1, y2) / self.selected.scale))
            right = min(self.selected.original.size[0], int(max(x1, x2) / self.selected.scale))
            bottom = min(self.selected.original.size[1], int(max(y1, y2) / self.selected.scale))
            if right > left + 5 and bottom > top + 5:
                self.selected.crop_box = (left, top, right, bottom)
                self.selected.invalidate()
                self._msg(f"CROPPED: {right-left}×{bottom-top}")
            self.crop_start = None
            self.crop_mode = False
            self._render()
            return
        self.drag_data["dragging"] = False

    def _add_image(self):
        paths = filedialog.askopenfilenames(filetypes=[
            ("Images", "*.jpg *.jpeg *.png *.webp *.tiff *.bmp"), ("All", "*.*")])
        for p in paths:
            img = load_image(p)
            ci = CanvasImage(img, x=20 + len(self.images) * 30, y=20 + len(self.images) * 30,
                             name=Path(p).name)
            self.images.append(ci)
        if paths:
            self._msg(f"ADDED {len(paths)} IMAGE(S)")
            self._log(f"ADDED {len(paths)} IMAGE(S): {', '.join(Path(p).name for p in paths)}")
            self._render()

    def _paste_image(self):
        """Paste image from clipboard or prompt for path."""
        import subprocess
        import io

        # Try image targets (png, jpeg, bmp)
        for mime in ("image/png", "image/jpeg", "image/bmp", "image/tiff"):
            try:
                result = subprocess.run(
                    ["xclip", "-selection", "clipboard", "-t", mime, "-o"],
                    capture_output=True, timeout=3)
                if result.returncode == 0 and len(result.stdout) > 100:
                    img = Image.open(io.BytesIO(result.stdout)).convert("RGBA")
                    ci = CanvasImage(img, x=50, y=50, name=f"paste_{len(self.images)+1}")
                    self.images.append(ci)
                    self._log(f"PASTE: {mime} from clipboard")
                    self._render()
                    return
            except Exception:
                continue

        # Try text content as file path(s)
        try:
            result = subprocess.run(
                ["xclip", "-selection", "clipboard", "-o"],
                capture_output=True, text=True, timeout=3)
            if result.returncode == 0:
                added = 0
                for line in result.stdout.strip().split("\n"):
                    path = line.strip().replace("file://", "").replace("%20", " ")
                    if Path(path).exists() and Path(path).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"):
                        img = load_image(path)
                        ci = CanvasImage(img, x=20 + len(self.images) * 30,
                                         y=20 + len(self.images) * 30, name=Path(path).name)
                        self.images.append(ci)
                        self._log(f"PASTE: file {Path(path).name}")
                        added += 1
                if added:
                    self._render()
                    return
        except Exception:
            pass

        # Fallback: open a quick path entry dialog
        self._paste_dialog()

    def _paste_dialog(self):
        """Quick dialog to type/paste an image path."""
        dlg = tk.Toplevel(self.root)
        dlg.title("Paste / Quick Add")
        dlg.geometry("500x100")
        dlg.configure(bg=PANEL)
        tk.Label(dlg, text="[  IMAGE PATH  ]", fg=ACCENT, bg=PANEL, font=(FONT, 11, "bold")).pack(pady=(10, 4))
        entry = tk.Entry(dlg, width=50, font=(FONT, 11), bg=BTN_BG, fg=TEXT, insertbackground=TEXT)
        entry.pack(padx=12)
        entry.focus_set()

        def submit(event=None):
            path = entry.get().strip().replace("file://", "").replace("%20", " ")
            if Path(path).exists():
                img = load_image(path)
                ci = CanvasImage(img, x=50, y=50, name=Path(path).name)
                self.images.append(ci)
                self._log(f"QUICK ADD: {Path(path).name}")
                self._render()
            else:
                self._log(f"NOT FOUND: {path}")
            dlg.destroy()

        entry.bind("<Return>", submit)
        tk.Button(dlg, text="[  ADD  ]", command=submit, bg=ACCENT, fg=TEXT,
                  font=(FONT, 10, "bold"), relief=tk.FLAT).pack(pady=8)

    def _select_all(self):
        for ci in self.images:
            ci.selected = True
        if self.images:
            self.selected = self.images[-1]
        self._msg(f"SELECTED ALL ({len(self.images)})")
        self._render()

    def _deselect_all(self):
        for ci in self.images:
            ci.selected = False
        self.selected = None
        self._msg("DESELECTED ALL")
        self._render()

    def _get_selected(self) -> list[CanvasImage]:
        return [ci for ci in self.images if ci.selected]

    def _remove_selected(self):
        sel = self._get_selected()
        if not sel:
            return
        for ci in sel:
            self.images.remove(ci)
        self._msg(f"REMOVED {len(sel)} IMAGE(S)")
        self.selected = None
        self._render()

    def _bring_forward(self):
        if not self.selected:
            return
        i = self.images.index(self.selected)
        if i < len(self.images) - 1:
            self.images[i], self.images[i + 1] = self.images[i + 1], self.images[i]
            self._render()

    def _send_backward(self):
        if not self.selected:
            return
        i = self.images.index(self.selected)
        if i > 0:
            self.images[i], self.images[i - 1] = self.images[i - 1], self.images[i]
            self._render()

    def _scale_sel(self, factor):
        for ci in self._get_selected():
            ci.scale *= factor
            ci.invalidate()
        self._render()
        n = len(self._get_selected())
        self._msg(f"SCALE: {int(factor*100)}% ({n} image{'s' if n!=1 else ''})")

    def _rotate_sel(self):
        for ci in self._get_selected():
            ci.rotation = (ci.rotation + 90) % 360
            ci.invalidate()
        self._render()

    def _fit_sel(self):
        if not self.selected:
            return
        ci = self.selected
        ow, oh = ci.original.size
        if ci.crop_box:
            ow = ci.crop_box[2] - ci.crop_box[0]
            oh = ci.crop_box[3] - ci.crop_box[1]
        ci.scale = min(self.artboard_w / ow, self.artboard_h / oh)
        ci.x = (self.artboard_w - int(ow * ci.scale)) // 2
        ci.y = (self.artboard_h - int(oh * ci.scale)) // 2
        ci.invalidate()
        self._render()
        self._msg("FIT TO ARTBOARD")

    def _fill_sel(self):
        if not self.selected:
            return
        ci = self.selected
        ow, oh = ci.original.size
        if ci.crop_box:
            ow = ci.crop_box[2] - ci.crop_box[0]
            oh = ci.crop_box[3] - ci.crop_box[1]
        ci.scale = max(self.artboard_w / ow, self.artboard_h / oh)
        ci.x = (self.artboard_w - int(ow * ci.scale)) // 2
        ci.y = (self.artboard_h - int(oh * ci.scale)) // 2
        ci.invalidate()
        self._render()
        self._msg("FILL ARTBOARD")

    def _toggle_crop(self):
        if not self.selected:
            self._msg("SELECT AN IMAGE FIRST")
            return
        self.crop_mode = not self.crop_mode
        self._msg("CROP MODE: ON" if self.crop_mode else "CROP MODE: OFF")

    def _reset_crop(self):
        if self.selected:
            self.selected.crop_box = None
            self.selected.invalidate()
            self._render()
            self._msg("CROP RESET")

    def _align(self, direction: str):
        sel = self._get_selected()
        if not sel:
            self._msg("SELECT IMAGE(S) FIRST")
            return
        for ci in sel:
            d = ci.display_img
            w, h = d.size
            if direction == "left":
                ci.x = 0
            elif direction == "right":
                ci.x = self.artboard_w - w
            elif direction == "top":
                ci.y = 0
            elif direction == "bottom":
                ci.y = self.artboard_h - h
            elif direction == "center":
                ci.x = (self.artboard_w - w) // 2
                ci.y = (self.artboard_h - h) // 2
        self._render()
        self._msg(f"ALIGN: {direction.upper()}")
        self._log(f"ALIGN: {direction} ({len(sel)} images)")

    def _snap_to_pixel(self):
        """Snap all selected images to integer pixel positions and round scale."""
        sel = self._get_selected()
        if not sel:
            self._msg("SELECT IMAGE(S) FIRST")
            return
        for ci in sel:
            ci.x = round(ci.x)
            ci.y = round(ci.y)
            # Round scale to produce integer dimensions
            if ci.crop_box:
                src_w = ci.crop_box[2] - ci.crop_box[0]
                src_h = ci.crop_box[3] - ci.crop_box[1]
            else:
                src_w, src_h = ci._source.size
            target_w = round(src_w * ci.scale)
            target_h = round(src_h * ci.scale)
            ci.scale = target_w / src_w  # pixel-perfect
            ci.invalidate()
        self._render()
        self._msg("SNAPPED TO PIXEL")
        self._log(f"SNAP TO PIXEL: {len(sel)} images")

    def _apply_filter(self, fn, name):
        sel = self._get_selected()
        if not sel:
            self._msg("SELECT AN IMAGE FIRST")
            return
        for ci in sel:
            ci.original = fn(ci._source.copy())  # always from pristine source
            ci.invalidate()
        self._render()
        self._msg(f"FILTER: {name.upper()} ({len(sel)} image{'s' if len(sel)!=1 else ''})")
        self._log(f"FILTER: {name.upper()} on {len(sel)} image(s)")

    def _undo_last(self):
        if self.images:
            removed = self.images.pop()
            self.selected = None
            self._render()
            self._msg(f"REMOVED: {removed.name}")

    def _export(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            initialfile=f"artboard_{self.artboard_w}x{self.artboard_h}.png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("WebP", "*.webp")])
        if not path:
            return
        output = Image.new("RGBA", (self.artboard_w, self.artboard_h), (255, 255, 255, 255))
        for ci in self.images:
            disp = ci.display_img
            output.paste(disp, (ci.x, ci.y), disp if disp.mode == "RGBA" else None)
        save_image(output, path)
        self._msg(f"EXPORTED → {Path(path).name}")
        self._log(f"EXPORT: {Path(path).name} ({self.artboard_w}×{self.artboard_h})")

    def _msg(self, text):
        self.status.config(text=f"[  {text}  ]")

    def _log(self, text):
        from datetime import datetime
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{ts}]  {text}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def run(self):
        self.root.after(100, self._auto_zoom)
        self.root.after(150, self._render)
        self.root.mainloop()


def main():
    app = ImagenCanvas()
    app.run()


if __name__ == "__main__":
    main()

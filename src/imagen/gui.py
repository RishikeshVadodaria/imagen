"""imagen GUI — HUD-styled single-image editor with grouped filter tabs."""

import sys
import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from PIL import Image, ImageTk

from imagen.core.loader import load_image, save_image
from imagen.core import adjust, transform
from imagen.core.filters import FILTERS, FILTER_GROUPS

# HUD Palette
BG = "#0d0d0d"
PANEL = "#141414"
PANEL_BORDER = "#2a2a2a"
ACCENT = "#cc3333"
WARM = "#cc7733"
TEXT = "#e8e8e8"
TEXT_DIM = "#666666"
CANVAS_BG = "#0a0a0a"
BTN_BG = "#1a1a1a"
BTN_HOVER = "#cc3333"
GOLD = "#f5a623"
TEAL = "#0abde3"
TAB_ACTIVE = "#cc3333"
TAB_INACTIVE = "#1a1a1a"
FONT = "Consolas"


class HudBtn(tk.Frame):
    def __init__(self, parent, text, command=None, width=None):
        super().__init__(parent, bg=PANEL)
        self._cmd = command
        self._lbl = tk.Label(
            self, text=text, font=(FONT, 10, "bold"),
            fg=TEXT, bg=BTN_BG, cursor="hand2", padx=10, pady=4,
            highlightbackground=PANEL_BORDER, highlightthickness=1,
        )
        if width:
            self._lbl.config(width=width)
        self._lbl.pack(fill=tk.X, padx=1, pady=1)
        self._lbl.bind("<Enter>", lambda e: self._lbl.config(bg=BTN_HOVER, fg="#ffffff"))
        self._lbl.bind("<Leave>", lambda e: self._lbl.config(bg=BTN_BG, fg=TEXT))
        self._lbl.bind("<Button-1>", lambda e: self._cmd() if self._cmd else None)


class FilterTab(tk.Label):
    """A clickable tab label."""

    def __init__(self, parent, text, command=None):
        super().__init__(parent, text=text, font=(FONT, 10, "bold"),
                         fg=TEXT_DIM, bg=TAB_INACTIVE, padx=12, pady=6, cursor="hand2")
        self._cmd = command
        self._active = False
        self.bind("<Button-1>", lambda e: self._cmd() if self._cmd else None)
        self.bind("<Enter>", lambda e: self.config(fg=TEXT) if not self._active else None)
        self.bind("<Leave>", lambda e: self.config(fg=TEXT_DIM) if not self._active else None)

    def set_active(self, active: bool):
        self._active = active
        self.config(bg=TAB_ACTIVE if active else TAB_INACTIVE,
                    fg="#ffffff" if active else TEXT_DIM)


class ImagenGUI:
    def __init__(self, image_path: str | None = None):
        self.root = tk.Tk()
        self.root.title("imagen")
        self.root.configure(bg=BG)
        self.root.geometry("1400x920")

        self.img: Image.Image | None = None
        self.original: Image.Image | None = None
        self.photo: ImageTk.PhotoImage | None = None
        self.history: list[Image.Image] = []
        self.zoom = 1.0
        self.image_path = ""
        self._filter_buttons: list[HudBtn] = []
        self._tabs: list[FilterTab] = []
        # Selection state
        self._sel_mode = "all"  # "rect", "circle", "pen", "all"
        self._sel_start = None
        self._sel_points: list[tuple[int, int]] = []  # for freehand
        self._mask: Image.Image | None = None  # L mode mask, 255=selected
        # Filter state
        self._current_filter_fn = None
        self._current_filter_name = ""

        self._build_ui()
        self._bind_keys()
        if image_path:
            self._open_file(image_path)

    def _build_ui(self):
        # ─── Top bar ───
        top = tk.Frame(self.root, bg=BG, height=40)
        top.pack(side=tk.TOP, fill=tk.X)
        top.pack_propagate(False)
        tk.Label(top, text="▐", fg=ACCENT, bg=BG, font=(FONT, 14)).pack(side=tk.LEFT, padx=(10, 0))
        tk.Label(top, text="IMAGEN", fg=TEXT, bg=BG, font=(FONT, 14, "bold")).pack(side=tk.LEFT, padx=4)
        self.title_label = tk.Label(top, text="", fg=TEXT_DIM, bg=BG, font=(FONT, 10))
        self.title_label.pack(side=tk.LEFT, padx=20)
        # File buttons in top bar
        HudBtn(top, "OPEN", self._open_dialog).pack(side=tk.RIGHT, padx=4, pady=4)
        HudBtn(top, "SAVE", self._save).pack(side=tk.RIGHT, padx=4, pady=4)
        HudBtn(top, "UNDO", self._undo).pack(side=tk.RIGHT, padx=4, pady=4)
        HudBtn(top, "RESET", self._reset).pack(side=tk.RIGHT, padx=4, pady=4)

        # ─── Filter tab bar ───
        tab_bar = tk.Frame(self.root, bg="#0a0a0a", height=36)
        tab_bar.pack(side=tk.TOP, fill=tk.X)
        tab_bar.pack_propagate(False)
        tk.Label(tab_bar, text="FILTERS:", fg=TEAL, bg="#0a0a0a",
                 font=(FONT, 9, "bold")).pack(side=tk.LEFT, padx=(10, 6), pady=4)

        for group_name in FILTER_GROUPS:
            tab = FilterTab(tab_bar, group_name, command=lambda g=group_name: self._show_group(g))
            tab.pack(side=tk.LEFT, padx=1, pady=3)
            self._tabs.append(tab)

        # Search box
        tk.Label(tab_bar, text="│", fg=PANEL_BORDER, bg="#0a0a0a", font=(FONT, 12)).pack(side=tk.LEFT, padx=4)
        tk.Label(tab_bar, text="🔍", fg=TEXT_DIM, bg="#0a0a0a", font=(FONT, 9)).pack(side=tk.LEFT)
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._on_search())
        search_entry = tk.Entry(tab_bar, textvariable=self._search_var, width=14, font=(FONT, 10),
                                bg=BTN_BG, fg=TEXT, insertbackground=TEXT, highlightthickness=0)
        search_entry.pack(side=tk.LEFT, padx=4, pady=4)

        # ─── Filter buttons area (horizontal scrollable) ───
        self.filter_frame = tk.Frame(self.root, bg=PANEL, height=50)
        self.filter_frame.pack(side=tk.TOP, fill=tk.X)
        self.filter_frame.pack_propagate(False)

        self.filter_canvas = tk.Canvas(self.filter_frame, bg=PANEL, highlightthickness=0, height=44)
        self.filter_inner = tk.Frame(self.filter_canvas, bg=PANEL)
        self.filter_canvas.create_window((0, 0), window=self.filter_inner, anchor=tk.NW)
        self.filter_inner.bind("<Configure>",
                               lambda e: self.filter_canvas.configure(scrollregion=self.filter_canvas.bbox("all")))
        self.filter_canvas.pack(fill=tk.BOTH, expand=True)
        # Scroll with mouse wheel
        self.filter_canvas.bind("<Button-4>", lambda e: self.filter_canvas.xview_scroll(-3, "units"))
        self.filter_canvas.bind("<Button-5>", lambda e: self.filter_canvas.xview_scroll(3, "units"))

        # ─── Filter intensity control ───
        ctrl_bar = tk.Frame(self.root, bg=PANEL, height=32)
        ctrl_bar.pack(side=tk.TOP, fill=tk.X)
        ctrl_bar.pack_propagate(False)
        tk.Label(ctrl_bar, text="INTENSITY:", fg=TEAL, bg=PANEL,
                 font=(FONT, 9, "bold")).pack(side=tk.LEFT, padx=(10, 4), pady=4)
        self._intensity = tk.IntVar(value=100)
        self._intensity_slider = tk.Scale(
            ctrl_bar, from_=0, to=100, orient=tk.HORIZONTAL, variable=self._intensity,
            bg=PANEL, fg=TEXT, troughcolor=BTN_BG, highlightthickness=0,
            font=(FONT, 8), length=200, sliderlength=14, activebackground=ACCENT,
            command=self._on_intensity_change)
        self._intensity_slider.pack(side=tk.LEFT, padx=4, pady=2)
        self._intensity_label = tk.Label(ctrl_bar, text="100%", fg=GOLD, bg=PANEL, font=(FONT, 10, "bold"))
        self._intensity_label.pack(side=tk.LEFT, padx=6)

        tk.Label(ctrl_bar, text="│", fg=PANEL_BORDER, bg=PANEL, font=(FONT, 12)).pack(side=tk.LEFT, padx=4)
        HudBtn(ctrl_bar, "⚙ PARAMS", self._show_params).pack(side=tk.LEFT, padx=4, pady=2)

        # ─── Main area ───
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # Left sidebar — adjustments
        left = tk.Frame(main, bg=PANEL, width=155, highlightbackground=PANEL_BORDER, highlightthickness=1)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 3))
        left.pack_propagate(False)

        self._sec(left, "ADJUST")
        for label, fn, arg in [
            ("BRIGHT +", adjust.brightness, 1.1), ("BRIGHT -", adjust.brightness, 0.9),
            ("CONTRAST +", adjust.contrast, 1.1), ("CONTRAST -", adjust.contrast, 0.9),
            ("SAT +", adjust.saturation, 1.15), ("SAT -", adjust.saturation, 0.85),
            ("SHARPEN", adjust.sharpness, 1.5), ("BLUR", adjust.blur, 2.0),
        ]:
            HudBtn(left, label, lambda f=fn, a=arg, l=label: self._apply(f, a, l)).pack(pady=1, padx=4, fill=tk.X)

        self._sec(left, "TRANSFORM")
        HudBtn(left, "ROTATE 90°", lambda: self._apply(transform.rotate, 90, "ROTATE")).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "FLIP H", lambda: self._apply_fn(transform.flip_horizontal, "FLIP H")).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "FLIP V", lambda: self._apply_fn(transform.flip_vertical, "FLIP V")).pack(pady=1, padx=4, fill=tk.X)

        self._sec(left, "ZOOM")
        HudBtn(left, "ZOOM +", self._zoom_in).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "ZOOM -", self._zoom_out).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "FIT", self._zoom_fit).pack(pady=1, padx=4, fill=tk.X)

        self._sec(left, "SELECTION")
        HudBtn(left, "□ RECTANGLE", lambda: self._set_sel_mode("rect")).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "○ CIRCLE", lambda: self._set_sel_mode("circle")).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "✎ FREEHAND", lambda: self._set_sel_mode("pen")).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "⊗ CLEAR SEL", self._clear_selection).pack(pady=1, padx=4, fill=tk.X)
        HudBtn(left, "⊞ SELECT ALL", lambda: self._set_sel_mode("all")).pack(pady=1, padx=4, fill=tk.X)

        # Canvas
        cf = tk.Frame(main, bg=PANEL_BORDER, bd=1)
        cf.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(cf, bg=CANVAS_BG, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        # Selection drawing events
        self.canvas.bind("<Button-1>", self._sel_start_ev)
        self.canvas.bind("<B1-Motion>", self._sel_drag_ev)
        self.canvas.bind("<ButtonRelease-1>", self._sel_end_ev)

        # ─── Bottom status ───
        sb = tk.Frame(self.root, bg=BG, height=24)
        sb.pack(side=tk.BOTTOM, fill=tk.X)
        sb.pack_propagate(False)
        self.status = tk.Label(sb, text="[  OPEN AN IMAGE TO START  ]", font=(FONT, 10), fg=GOLD, bg=BG)
        self.status.pack(side=tk.LEFT, padx=10)
        self.dim_label = tk.Label(sb, text="", font=(FONT, 10), fg=TEXT_DIM, bg=BG)
        self.dim_label.pack(side=tk.RIGHT, padx=10)

        # Show first group
        self._show_group("SOCIAL")

    def _sec(self, parent, text):
        tk.Label(parent, text=f"[ {text} ]", font=(FONT, 9, "bold"),
                 fg=TEAL, bg=PANEL, anchor=tk.W).pack(fill=tk.X, padx=6, pady=(10, 3))

    def _show_group(self, group_name: str):
        """Switch filter tab — show buttons for that group."""
        # Update tab highlights
        for tab in self._tabs:
            tab.set_active(tab.cget("text") == group_name)
        # Clear old buttons
        for w in self.filter_inner.winfo_children():
            w.destroy()
        # Add new buttons
        names = FILTER_GROUPS.get(group_name, [])
        for name in names:
            if name in FILTERS:
                fn = FILTERS[name]
                btn = tk.Label(self.filter_inner, text=name, font=(FONT, 9, "bold"),
                               fg=TEXT, bg=BTN_BG, padx=10, pady=6, cursor="hand2",
                               highlightbackground=PANEL_BORDER, highlightthickness=1)
                btn.pack(side=tk.LEFT, padx=2, pady=4)
                btn.bind("<Enter>", lambda e, b=btn: b.config(bg=ACCENT, fg="#ffffff"))
                btn.bind("<Leave>", lambda e, b=btn: b.config(bg=BTN_BG, fg=TEXT))
                btn.bind("<Button-1>", lambda e, f=fn, n=name: self._apply_filter(f, n))

    def _on_search(self):
        """Filter the filter strip by search query."""
        query = self._search_var.get().strip().lower()
        if not query:
            return
        # Deactivate all tabs
        for tab in self._tabs:
            tab.set_active(False)
        # Show matching filters
        for w in self.filter_inner.winfo_children():
            w.destroy()
        for name, fn in FILTERS.items():
            if query in name:
                btn = tk.Label(self.filter_inner, text=name, font=(FONT, 9, "bold"),
                               fg=TEXT, bg=BTN_BG, padx=10, pady=6, cursor="hand2",
                               highlightbackground=PANEL_BORDER, highlightthickness=1)
                btn.pack(side=tk.LEFT, padx=2, pady=4)
                btn.bind("<Enter>", lambda e, b=btn: b.config(bg=ACCENT, fg="#ffffff"))
                btn.bind("<Leave>", lambda e, b=btn: b.config(bg=BTN_BG, fg=TEXT))
                btn.bind("<Button-1>", lambda e, f=fn, n=name: self._apply_filter(f, n))

    def _set_sel_mode(self, mode: str):
        if mode == "all":
            self._mask = None
            self._sel_mode = "all"
            self._msg("SELECT: ENTIRE IMAGE")
            self._refresh_canvas()
        else:
            self._sel_mode = mode
            self._sel_points = []
            names = {"rect": "RECTANGLE", "circle": "CIRCLE", "pen": "FREEHAND"}
            self._msg(f"SELECT: {names[mode]} — draw on image")

    def _clear_selection(self):
        self._mask = None
        self._sel_mode = "all"
        self._msg("SELECTION CLEARED")
        self._refresh_canvas()

    def _canvas_to_img(self, cx, cy) -> tuple[int, int]:
        """Convert canvas coords to image pixel coords."""
        if not self.img:
            return 0, 0
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        iw, ih = self.img.size
        dw = int(iw * self.zoom)
        dh = int(ih * self.zoom)
        ox = (cw - dw) // 2
        oy = (ch - dh) // 2
        ix = int((cx - ox) / self.zoom)
        iy = int((cy - oy) / self.zoom)
        return max(0, min(iw - 1, ix)), max(0, min(ih - 1, iy))

    def _sel_start_ev(self, event):
        if self._sel_mode == "all" or not self.img:
            return
        self._sel_start = (event.x, event.y)
        if self._sel_mode == "pen":
            self._sel_points = [self._canvas_to_img(event.x, event.y)]

    def _sel_drag_ev(self, event):
        if self._sel_mode == "all" or not self.img or not self._sel_start:
            return
        if self._sel_mode == "pen":
            self._sel_points.append(self._canvas_to_img(event.x, event.y))
            # Draw trail on canvas
            if len(self._sel_points) >= 2:
                cw = self.canvas.winfo_width()
                ch = self.canvas.winfo_height()
                iw, ih = self.img.size
                dw = int(iw * self.zoom)
                dh = int(ih * self.zoom)
                ox = (cw - dw) // 2
                oy = (ch - dh) // 2
                p = self._sel_points[-2]
                q = self._sel_points[-1]
                self.canvas.create_line(
                    ox + p[0] * self.zoom, oy + p[1] * self.zoom,
                    ox + q[0] * self.zoom, oy + q[1] * self.zoom,
                    fill=GOLD, width=2)
        else:
            # Preview rect/circle
            self._refresh_canvas()
            x1, y1 = self._sel_start
            x2, y2 = event.x, event.y
            if self._sel_mode == "rect":
                self.canvas.create_rectangle(x1, y1, x2, y2, outline=GOLD, width=2, dash=(4, 4))
            elif self._sel_mode == "circle":
                self.canvas.create_oval(x1, y1, x2, y2, outline=GOLD, width=2, dash=(4, 4))

    def _sel_end_ev(self, event):
        if self._sel_mode == "all" or not self.img or not self._sel_start:
            return
        from PIL import ImageDraw
        iw, ih = self.img.size
        mask = Image.new("L", (iw, ih), 0)
        draw = ImageDraw.Draw(mask)

        if self._sel_mode == "rect":
            p1 = self._canvas_to_img(*self._sel_start)
            p2 = self._canvas_to_img(event.x, event.y)
            left, right = sorted([p1[0], p2[0]])
            top, bottom = sorted([p1[1], p2[1]])
            draw.rectangle([left, top, right, bottom], fill=255)
            self._msg(f"RECT: {right-left}×{bottom-top}")

        elif self._sel_mode == "circle":
            p1 = self._canvas_to_img(*self._sel_start)
            p2 = self._canvas_to_img(event.x, event.y)
            left, right = sorted([p1[0], p2[0]])
            top, bottom = sorted([p1[1], p2[1]])
            draw.ellipse([left, top, right, bottom], fill=255)
            self._msg(f"CIRCLE: {right-left}×{bottom-top}")

        elif self._sel_mode == "pen":
            self._sel_points.append(self._canvas_to_img(event.x, event.y))
            if len(self._sel_points) > 2:
                draw.polygon(self._sel_points, fill=255)
                self._msg(f"FREEHAND: {len(self._sel_points)} points")

        self._mask = mask
        self._sel_start = None
        self._sel_points = []
        self._refresh_canvas()
        self._draw_mask_overlay()

    def _draw_mask_overlay(self):
        """Show selection as a tinted overlay."""
        if not self._mask or not self.img:
            return
        import numpy as np_
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        iw, ih = self.img.size
        dw = int(iw * self.zoom)
        dh = int(ih * self.zoom)
        ox = (cw - dw) // 2
        oy = (ch - dh) // 2
        # Create semi-transparent overlay showing unselected as dark
        mask_resized = self._mask.resize((dw, dh), Image.BILINEAR)
        overlay = Image.new("RGBA", (dw, dh), (204, 51, 51, 40))
        mask_inv = Image.eval(mask_resized, lambda x: 255 - x)
        overlay.putalpha(mask_inv)
        self._overlay_photo = ImageTk.PhotoImage(overlay)
        self.canvas.create_image(ox, oy, image=self._overlay_photo, anchor=tk.NW)

    def _bind_keys(self):
        self.root.bind("<Control-o>", lambda e: self._open_dialog())
        self.root.bind("<Control-s>", lambda e: self._save())
        self.root.bind("<Control-z>", lambda e: self._undo())
        self.root.bind("<Control-r>", lambda e: self._reset())
        self.root.bind("<plus>", lambda e: self._zoom_in())
        self.root.bind("<minus>", lambda e: self._zoom_out())

    def _open_dialog(self):
        path = filedialog.askopenfilename(filetypes=[
            ("Images", "*.jpg *.jpeg *.png *.webp *.tiff *.bmp"), ("All", "*.*")])
        if path:
            self._open_file(path)

    def _open_file(self, path: str):
        self.image_path = path
        self.img = load_image(path)
        self.original = self.img.copy()
        self.history.clear()
        self.zoom = 1.0
        self.title_label.config(text=Path(path).name)
        self.root.after(50, self._zoom_fit)
        self._msg(f"LOADED: {Path(path).name}")
        self._update_dim()

    def _refresh_canvas(self):
        if not self.img:
            return
        w = max(1, int(self.img.size[0] * self.zoom))
        h = max(1, int(self.img.size[1] * self.zoom))
        display = self.img.resize((w, h), Image.BILINEAR)
        self.photo = ImageTk.PhotoImage(display)
        self.canvas.delete("all")
        cx = self.canvas.winfo_width() // 2
        cy = self.canvas.winfo_height() // 2
        self.canvas.create_image(cx, cy, image=self.photo, anchor=tk.CENTER)

    def _push_history(self):
        self.history.append(self.img.copy())
        if len(self.history) > 30:
            self.history.pop(0)

    def _apply(self, fn, arg, desc):
        if not self.img:
            return
        self._push_history()
        self.img = fn(self.img, arg)
        self._refresh_canvas()
        self._msg(f"► {desc}")
        self._update_dim()

    def _apply_fn(self, fn, desc):
        if not self.img:
            return
        self._push_history()
        self.img = fn(self.img)
        self._refresh_canvas()
        self._msg(f"► {desc}")
        self._update_dim()

    def _on_intensity_change(self, val):
        """Re-apply current filter at new intensity when slider changes."""
        self._intensity_label.config(text=f"{self._intensity.get()}%")
        if self._current_filter_fn and self.original:
            self._apply_filter_at_intensity(self._current_filter_fn, self._current_filter_name)

    def _apply_filter_at_intensity(self, fn, name):
        """Apply filter blended with original at current intensity."""
        import numpy as np_b
        intensity = self._intensity.get() / 100.0
        filtered = fn(self.original.copy())
        if intensity >= 1.0:
            result = filtered
        elif intensity <= 0.0:
            result = self.original.copy()
        else:
            orig_arr = np_b.array(self.original, dtype=np_b.float32)
            filt_arr = np_b.array(filtered, dtype=np_b.float32)
            blended = orig_arr * (1 - intensity) + filt_arr * intensity
            result = Image.fromarray(np_b.clip(blended, 0, 255).astype(np_b.uint8), self.original.mode)

        if self._mask and self._sel_mode != "all":
            import numpy as np_m
            img_arr = np_m.array(self.img if self.img else self.original, dtype=np_m.float32)
            res_arr = np_m.array(result, dtype=np_m.float32)
            mask_arr = np_m.array(self._mask, dtype=np_m.float32)[..., np_m.newaxis] / 255.0
            blended = img_arr * (1 - mask_arr) + res_arr * mask_arr
            self.img = Image.fromarray(np_m.clip(blended, 0, 255).astype(np_m.uint8), self.original.mode)
        else:
            self.img = result

        self._refresh_canvas()
        if self._mask:
            self._draw_mask_overlay()

    def _show_params(self):
        """Show filter parameter controls for the current filter."""
        from imagen.core.filters import FILTER_PARAMS
        if not self._current_filter_name:
            self._msg("APPLY A FILTER FIRST")
            return
        params = FILTER_PARAMS.get(self._current_filter_name)
        if not params:
            self._msg(f"NO PARAMS FOR: {self._current_filter_name.upper()}")
            return
        # Open param dialog
        dlg = tk.Toplevel(self.root)
        dlg.title(f"⚙ {self._current_filter_name}")
        dlg.geometry("350x" + str(60 + len(params) * 50))
        dlg.configure(bg=PANEL)
        tk.Label(dlg, text=f"[  {self._current_filter_name.upper()}  ]",
                 fg=ACCENT, bg=PANEL, font=(FONT, 12, "bold")).pack(pady=(10, 6))

        sliders = {}
        for pname, (pmin, pmax, pdefault, plabel) in params.items():
            f = tk.Frame(dlg, bg=PANEL)
            f.pack(fill=tk.X, padx=12, pady=2)
            tk.Label(f, text=plabel, fg=TEXT, bg=PANEL, font=(FONT, 9), width=12, anchor=tk.W).pack(side=tk.LEFT)
            var = tk.DoubleVar(value=pdefault)
            s = tk.Scale(f, from_=pmin, to=pmax, orient=tk.HORIZONTAL, variable=var,
                         bg=PANEL, fg=TEXT, troughcolor=BTN_BG, highlightthickness=0,
                         font=(FONT, 8), length=160, resolution=0.1 if pmax <= 10 else 1,
                         activebackground=ACCENT)
            s.pack(side=tk.LEFT, padx=4)
            sliders[pname] = var

        def apply_params():
            kwargs = {k: v.get() for k, v in sliders.items()}
            from imagen.core.filters import PARAM_FILTERS
            fn = PARAM_FILTERS[self._current_filter_name]
            self._push_history()
            self._current_filter_fn = lambda img, kw=kwargs: fn(img, **kw)
            self._apply_filter_at_intensity(self._current_filter_fn, self._current_filter_name)
            self._msg(f"PARAMS: {self._current_filter_name.upper()}")

        tk.Button(dlg, text="[  APPLY  ]", command=apply_params, bg=ACCENT, fg=TEXT,
                  font=(FONT, 10, "bold"), relief=tk.FLAT).pack(pady=10)

    def _apply_filter(self, fn, name):
        if not self.original:
            return
        self._push_history()
        self._current_filter_fn = fn
        self._current_filter_name = name
        self._apply_filter_at_intensity(fn, name)
        self._msg(f"FILTER: {name.upper()} @ {self._intensity.get()}%"
                  + (" (selection)" if self._mask else ""))
        self._update_dim()

    def _undo(self):
        if self.history:
            self.img = self.history.pop()
            self._refresh_canvas()
            self._msg("◄ UNDO")
            self._update_dim()
        else:
            self._msg("NOTHING TO UNDO")

    def _reset(self):
        if not self.original:
            return
        self._push_history()
        self.img = self.original.copy()
        self._refresh_canvas()
        self._msg("⊗ RESET")
        self._update_dim()

    def _save(self):
        if not self.img:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=Path(self.image_path).suffix,
            initialfile=Path(self.image_path).stem + "_edited" + Path(self.image_path).suffix,
            filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png"), ("WebP", "*.webp"), ("All", "*.*")])
        if path:
            save_image(self.img, path)
            self._msg(f"SAVED → {Path(path).name}")

    def _zoom_in(self):
        self.zoom = min(self.zoom * 1.25, 5.0)
        self._refresh_canvas()

    def _zoom_out(self):
        self.zoom = max(self.zoom * 0.8, 0.1)
        self._refresh_canvas()

    def _zoom_fit(self):
        if not self.img:
            return
        self.root.update_idletasks()
        cw = self.canvas.winfo_width() or 900
        ch = self.canvas.winfo_height() or 600
        iw, ih = self.img.size
        self.zoom = min(cw / iw, ch / ih, 1.0) * 0.92
        self._refresh_canvas()

    def _msg(self, text):
        self.status.config(text=f"[  {text}  ]")

    def _update_dim(self):
        if self.img:
            w, h = self.img.size
            self.dim_label.config(text=f"{w}×{h}  zoom:{int(self.zoom * 100)}%")

    def run(self):
        self.root.mainloop()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else None
    if path and not Path(path).exists():
        print(f"File not found: {path}")
        sys.exit(1)
    app = ImagenGUI(path)
    app.run()


if __name__ == "__main__":
    main()

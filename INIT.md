# imagen — Personal Image Editing & Enhancement CLI

## Motivation

Tired of juggling multiple apps to get the right look on trip photos before posting to social media. This project is a single, self-contained tool that lives close to the terminal and gives full control over image editing — no web apps, no subscriptions, no bloat.

## Core Philosophy

- **Terminal-first**: CLI interface with immediate visual feedback (image preview in terminal or a minimal viewer window).
- **Pipeline-oriented**: Chain operations together like Unix pipes — crop | adjust | filter | export.
- **Personal**: Built for one user's workflow. No accounts, no cloud, no compromise.
- **Extensible**: Easy to add new filters/styles as simple modules.

## Planned Capabilities

### Phase 1 — Foundation
- Load/save common formats (JPEG, PNG, WebP, TIFF)
- Basic adjustments: brightness, contrast, saturation, sharpness, exposure
- Crop, resize, rotate, flip
- Terminal image preview (sixel/kitty protocol or fallback to external viewer)

### Phase 2 — Filters & Styles
- Preset filters (film emulations, moody tones, vibrant travel looks)
- Custom filter definitions (YAML/TOML config files)
- Batch processing across a folder of images
- Before/after comparison view

### Phase 3 — Advanced
- Curves and levels adjustment
- Selective color grading (shadows/midtones/highlights)
- Vignette, grain, and texture overlays
- EXIF metadata viewing/stripping
- Export profiles (e.g., "Instagram square", "story 9:16", "desktop wallpaper")

## Tech Stack (Proposed)

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Python | Rich imaging ecosystem, fast iteration |
| Image processing | Pillow + numpy | Flexible pixel manipulation |
| CLI framework | Typer or Click | Clean arg parsing, subcommands |
| Terminal preview | libsixel / kitty icat | Inline image preview without leaving terminal |
| Config | TOML | Human-readable filter/preset definitions |

## Usage Vision

```bash
# Quick adjust and preview
imagen adjust photo.jpg --brightness +10 --contrast +5 --preview

# Apply a preset filter
imagen filter photo.jpg --preset warm-film --output edited.jpg

# Chain operations
imagen pipe photo.jpg --crop 1:1 --resize 1080x1080 --filter golden-hour --export insta-ready.jpg

# Batch process a trip folder
imagen batch ./iceland-trip/ --filter moody-teal --export ./edited/
```

## Project Structure

```
imagen/
├── imagen/
│   ├── __init__.py
│   ├── cli.py          # Entry point & command definitions
│   ├── core/
│   │   ├── loader.py   # Image I/O
│   │   ├── adjust.py   # Brightness, contrast, etc.
│   │   ├── transform.py # Crop, resize, rotate
│   │   └── filters.py  # Filter engine
│   ├── presets/         # TOML filter definitions
│   └── preview.py      # Terminal image display
├── pyproject.toml
└── README.md
```

## Next Steps

1. Set up Python project scaffolding (pyproject.toml, src layout)
2. Implement image loader with format detection
3. Build basic adjustment commands (brightness, contrast, saturation)
4. Add terminal preview support
5. Create first custom filter preset

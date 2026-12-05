# woslicer icons

Sources of the woslicer app icon: a retro waveform device rendered in Blender. Its screen shows
the brand waveform of `src-tauri/icons/app.svg` in the core repository.

## Build

Requirements: Blender 5.3 and [uv](https://docs.astral.sh/uv/).

    uv run build.py

The build finds Blender through the `BLENDER` environment variable, then `PATH`, then the default
Windows install. It writes:

- `app/icon/`: the icon files, `icon.ico` and `icon-<N>.png`. Commit them. The core repository
  uses `icon.ico`, `icon-16.png`, `icon-24.png`, `icon-32.png` and `icon-128.png` as the retro
  icon in `src-tauri/icons/retro/`. After a change, copy these files there.
- `build/app/`: textures, renders, Blender logs, and `sheet.png`, which shows each size on white,
  classic desktop blue and dark gray. Git ignores this folder.

## Files

- `app/brand.py`: brand colors, waveform geometry, and the pixel layouts of the small sizes.
- `app/gen_screen.py`: the screen textures.
- `app/build_scene.py`: the Blender scene. `--px N` renders the N pixel size with the screen on
  the pixel grid.
- `pack_icons.py`: the icon files. `preview_sheet.py`: the comparison sheet.

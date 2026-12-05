# woslicer icons

Sources of the retro woslicer icons:

- The app icon: a retro waveform device rendered in Blender. Its screen shows the brand waveform
  of `src-tauri/icons/app.svg` in the core repository.
- The interface icons: pixel art that a script draws in the colors of the app icon. The core
  repository shows them in place of its line icons while the retro icon is on.

## Build the app icon

Requirements: Blender 5.3 and [uv](https://docs.astral.sh/uv/).

    uv run build.py

The build finds Blender through the `BLENDER` environment variable, then `PATH`, then the default
Windows install. It writes:

- `app/icon/`: the icon files, `icon.ico` and `icon-<N>.png`. Commit them. The core repository
  uses `icon.ico`, `icon-16.png`, `icon-24.png`, `icon-32.png` and `icon-128.png` as the retro
  icon in `src-tauri/icons/retro/`. After a change, copy these files there.
- `build/app/`: textures, renders, Blender logs, and `sheet.png`, which shows each size on white,
  classic desktop blue and dark gray. Git ignores this folder.

## Build the interface icons

Requirements: [uv](https://docs.astral.sh/uv/).

    uv run build_ui.py

It writes:

- `ui/icon/<name>-<N>.png`: the frames of each icon for N = 16, 24 and 32, the 1x, 1.5x and 2x
  frames of a 16 CSS pixel icon. Commit them. Each name is the name of an icon in
  `src/ui/AppIcon.vue` of the core repository. After a change, copy all the frames to
  `src/ui/retro-icons/` there; its test `scripts/retro-icons.test.mjs` checks the names and sizes.
- `build/ui/`: `zoom-1.png` and `zoom-2.png` show the frames enlarged on the face color of the
  classic theme. `native.png` shows the frames at their size on the surfaces of the themes,
  enlarged two times. Git ignores this folder.

## Files

- `app/brand.py`: brand colors, waveform geometry, and the pixel layouts of the small sizes.
- `app/gen_screen.py`: the screen textures.
- `app/build_scene.py`: the Blender scene. `--px N` renders the N pixel size with the screen on
  the pixel grid.
- `pack_icons.py`: the icon files. `preview_sheet.py`: the comparison sheet.
- `ui/pixelart.py`: pixel sets and the canvas that draws a part with its outline and bevel.
- `ui/icons.py`: the drawing of each interface icon at each size.

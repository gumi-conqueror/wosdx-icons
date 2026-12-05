# wosdx-icons

The retro icons of [woslicer-dx](https://github.com/gumi-conqueror/woslicer-dx):

- The app icon: a retro waveform device rendered in Blender. Its screen shows the brand waveform
  of `src-tauri/icons/app.svg` in the core repository.
- The empty device: the same device with only a flat line on its screen. The core repository
  shows it where no audio is loaded.
- The interface icons: pixel art that a script draws in the colors of the app icon. The core
  repository shows them in place of its line icons while the retro icon is on.
- The controller icons: pixel art of each button and stick motion of an Xbox style controller,
  seen from above the front. The core repository shows them in place of its controller icons
  while the retro icon is on.
- The interface pictures: larger pixel art in the same style. The game controller and the YuanCon
  of the status bar are seen from above the front, so that their depth shows. The warning is the
  warning of the message boxes.

The images are in `images/`. The Python package in `src/wosdx_icons/` makes them. Its commands
run with [uv](https://docs.astral.sh/uv/).

## Build the app icon

Requirements: uv and Blender 5.3.

    uv run build-app

The build finds Blender through the `BLENDER` environment variable, then `PATH`, then the default
Windows install. It writes:

- `images/app-icon/`: the icon files, `icon.ico` and `icon-<N>.png`. Commit them. The core
  repository uses `icon.ico`, `icon-16.png`, `icon-24.png`, `icon-32.png` and `icon-128.png` as the
  retro icon in `src-tauri/icons/retro/`. After a change, copy these files there.
- `images/pictures/empty-<N>.png`: the empty device for N = 32, 48 and 64, the 1x, 1.5x and 2x
  frames of a 32 CSS pixel picture. Commit them. After a change, copy them to
  `src/ui/retro-pictures/` in the core repository; its test `scripts/retro-icons.test.mjs` checks
  the names and sizes.
- `build/app/`: textures, renders, Blender logs, and `sheet.png`, which shows each size on white,
  classic desktop blue and dark gray. Git ignores this folder.

Each build renders all sizes again. The renders can differ from the committed files by a few
color steps. Keep the committed files if the change has no other reason.

## View the scene in Blender

    uv run open-scene [--px N [--empty]]

The Blender window shows the scene that `build_scene.py` makes, to help read the code. It opens in
the camera view with the render engine, and F12 renders the image of `build-app`. The scene is for
viewing only: Blender does not ask to save it, and the command changes no file in `images/`.

- Without `--px`: the scene of the large sizes.
- With `--px N`: the scene of the N pixel icon, for N = 16, 24, 32, 48 or 64.
- With `--empty` also: the empty device, for N = 32, 48 or 64.

## Build the interface icons and pictures

Requirements: uv.

    uv run build-ui

It writes:

- `images/icons/<name>-<N>.png`: the frames of each icon for N = 16, 24 and 32, the 1x, 1.5x and
  2x frames of a 16 CSS pixel icon. Commit them. Each name is the name of an icon in
  `src/ui/AppIcon.vue` of the core repository. After a change, copy all the frames to
  `src/ui/retro-icons/` there; its test `scripts/retro-icons.test.mjs` checks the names and sizes.
- `images/controls/<name>-<N>.png`: the frames of each controller icon for N = 24, 36 and 48, the
  1x, 1.5x and 2x frames of a 24 CSS pixel icon. Commit them. Each name is a control of
  `src/input/gamepad.ts` in the core repository. After a change, copy all the frames to
  `src/input/retro-controls/` there; its test `scripts/retro-icons.test.mjs` checks the names and
  sizes.
- `images/devices/<name>-<W>x<H>.png`: the frames of the device pictures at 1x, 1.5x and 2x. W
  and H are the frame size in pixels; the 1x frame has the CSS size. Commit them. Each name is an
  input device of the core repository. After a change, copy all the frames to
  `src/input/retro-devices/` there; its test `scripts/retro-icons.test.mjs` checks the names and
  sizes.
- `images/pictures/warning-<N>.png`: the warning for N = 32, 48 and 64, the 1x, 1.5x and 2x
  frames of a 32 CSS pixel picture. Commit them. After a change, copy them to
  `src/ui/retro-pictures/` in the core repository.
- `build/ui/`: `zoom-1.png` and `zoom-2.png` show the icon frames enlarged on the face color of
  the classic theme. `native.png` shows the icon frames at their size on the surfaces of the
  themes, enlarged two times. `controls-zoom.png` and `controls-native.png` show the controller
  icons, and `pictures-zoom.png` and `pictures-native.png` show the pictures, in the same way. Git
  ignores this folder.

## Files

In `src/wosdx_icons/`:

- `brand.py`: brand colors, waveform geometry, and the pixel layouts of the small sizes.
- `gen_screen.py`: the screen textures, also the flat line of the empty device.
- `build_scene.py`: the Blender scene. Blender runs this file with its own Python.
- `pack_icons.py`: the icon files and the pictures. `preview_sheet.py`: the comparison sheet.
- `build_app.py`: the commands `build-app` and `open-scene`.
- `pixelart.py`: pixel sets and the canvas that draws a part with its outline and bevel.
- `ui_icons.py`: the drawing of each interface icon at each size.
- `ui_controls.py`: the drawing of each controller icon at each size.
- `ui_pictures.py`: the drawing of each interface picture at each display scale.
- `build_ui.py`: the command `build-ui`.

## License

The code is under the MIT License: see [LICENSE](LICENSE). The images in `images/` are under the
Creative Commons Attribution 4.0 International License (CC BY 4.0): see
[LICENSE-IMAGES](LICENSE-IMAGES). Credit them as "wosdx-icons, copyright (c) 2026 woslicer-dx
contributors, CC BY 4.0", with a link to this repository.

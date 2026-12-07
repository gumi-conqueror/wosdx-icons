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
- The YuanCon icons: the turntable with the arrow of each turntable direction, and the YuanCon
  with its seven numbered keys, in layers that light up the keys. The core repository shows them
  in place of its YuanCon drawings while the retro icon is on.
- The mouse icons: pixel art of each mouse gesture of the input hints, a beige mouse with the
  pressed button or the wheel lit and the mark of the gesture beside it. The key cap: the frame of
  a beige key for a CSS border image. The core repository shows them in place of its mouse
  drawings and its key labels while the retro icon is on.
- The interface pictures: larger pixel art in the same style. The game controller, the YuanCon,
  and the keyboard with its mouse of the status bar are seen from above the front, so that their
  depth shows. The warning is the warning of the message boxes.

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
- `images/yuancon/`: the YuanCon images. `<name>-<N>.png` are the frames of the turntable icons for
  N = 24, 36 and 48, the 1x, 1.5x and 2x frames of a 24 CSS pixel icon; each name is a turntable
  direction of `src/input/yuancon/protocol.ts` in the core repository. `<layer>-<W>x<H>.png` are
  the frames of the layers of the YuanCon picture at 1x, 1.5x and 2x: `yuancon` is the controller,
  `yuancon-key0` to `yuancon-key6` are the lit keys and `yuancon-positive` and `yuancon-negative`
  are the arrows of the turntable directions. Commit them. After a change, copy all the files to
  `src/input/retro-yuancon/` in the core repository; its test `scripts/retro-icons.test.mjs`
  checks the names and sizes.
- `images/mouse/<name>-<W>x<H>.png`: the frames of each mouse icon at 1x, 1.5x and 2x, for a
  32 x 24 CSS pixel icon. Each name is a mouse gesture of `src/ui/mouse.ts` in the core repository:
  `<button>-<action>` or `wheel`. Commit them. After a change, copy all the frames to
  `src/ui/retro-mouse/` there; its test `scripts/retro-icons.test.mjs` checks the names and sizes.
- `images/keycap/keycap-<W>x<H>.png`: the key cap frame at 1x, 1.5x and 2x. The borders are 2 CSS
  pixels at the top, the left and the right, and 4 CSS pixels at the bottom; one pixel in the
  middle is the top face. Commit them. After a change, copy them to `src/input/retro-keycap/` in
  the core repository; its test `scripts/retro-icons.test.mjs` checks the sizes.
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
  themes, enlarged two times. `toolbar-zoom.png` and `toolbar-native.png` show the icons of the
  toolbar commands in the same way. `controls-zoom.png` and `controls-native.png` show the controller
  icons, `yuancon-zoom.png` and `yuancon-native.png` the turntable icons, `mouse-zoom.png` and
  `mouse-native.png` the mouse icons and a key with the key cap frame, and `pictures-zoom.png`
  and `pictures-native.png` the pictures, in the same way. `yuancon-picture-zoom.png` and
  `yuancon-picture-native.png` show the YuanCon picture without layers, with the lit keys of one
  row and the arrow of one turntable direction, and with the other row and direction; the native
  sheet is not enlarged. Git ignores this folder.

## Files

In `src/wosdx_icons/`:

- `brand.py`: brand colors, waveform geometry, and the pixel layouts of the small sizes.
- `gen_screen.py`: the screen textures, also the flat line of the empty device.
- `build_scene.py`: the Blender scene. Blender runs this file with its own Python.
- `pack_icons.py`: the icon files and the pictures. `preview_sheet.py`: the comparison sheet.
- `build_app.py`: the commands `build-app` and `open-scene`.
- `pixelart.py`: pixel sets and the canvas that draws a part with its outline and bevel.
- `ui_icons.py`: the drawing of each interface icon at each size.
- `ui_toolbar.py`: the drawing of each icon of the toolbar commands at each size.
- `ui_controls.py`: the drawing of each controller icon at each size.
- `ui_yuancon.py`: the drawing of the turntable icons and of the layers of the YuanCon picture.
- `ui_mouse.py`: the drawing of each mouse icon at each size and of the key cap frame.
- `ui_pictures.py`: the drawing of each interface picture at each display scale.
- `build_ui.py`: the command `build-ui`.

## License

The code is under the MIT License: see [LICENSE](LICENSE). The images in `images/` are under the
Creative Commons Attribution 4.0 International License (CC BY 4.0): see
[LICENSE-IMAGES](LICENSE-IMAGES). Credit them as "wosdx-icons, copyright (c) 2026 woslicer-dx
contributors, CC BY 4.0", with a link to this repository.

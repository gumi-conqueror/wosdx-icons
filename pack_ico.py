# 把渲染出的大图裁边、缩放并打包成多尺寸 ico（16/32/48/256），同时输出各尺寸 PNG
import sys
from PIL import Image, ImageFilter
src = sys.argv[1] if len(sys.argv) > 1 else "mycomputer_render.png"
name = sys.argv[2] if len(sys.argv) > 2 else "mycomputer"
im = Image.open(src).convert("RGBA")
box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
im = im.crop(box)
s = max(im.size); pad = int(s * 0.04)
canvas = Image.new("RGBA", (s + 2*pad, s + 2*pad), (0, 0, 0, 0))
canvas.paste(im, ((canvas.width - im.width)//2, (canvas.height - im.height)//2), im)
frames = []
for n in (256, 48, 32, 16):
    f = canvas.resize((n, n), Image.LANCZOS)
    if n <= 32: f = f.filter(ImageFilter.UnsharpMask(radius=0.6, percent=70, threshold=2))
    f.save(f"{name}_{n}.png"); frames.append(f)
frames[0].save(f"{name}.ico", sizes=[(f.width, f.height) for f in frames], append_images=frames[1:])
print("saved", f"{name}.ico", [f.size for f in frames])

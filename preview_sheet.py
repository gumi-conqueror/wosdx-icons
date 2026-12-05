# 把各尺寸图标拼成对比图：三种背景（白、经典桌面蓝、深灰）× 原尺寸与放大
# 用法： python preview_sheet.py <名字前缀> [输出文件]
# 读取 <前缀>_256.png、_48.png、_32.png、_16.png
import sys
from PIL import Image, ImageDraw

name = sys.argv[1] if len(sys.argv) > 1 else "mycomputer"
out = sys.argv[2] if len(sys.argv) > 2 else f"{name}_sheet.png"
sizes = (256, 48, 32, 16)
icons = {n: Image.open(f"{name}_{n}.png").convert("RGBA") for n in sizes}
backgrounds = [(255, 255, 255), (58, 110, 165), (40, 42, 48)]
zoom = {48: 4, 32: 6, 16: 12}          # 放大后都是 192 像素，用最近邻看清像素
gap = 24
cols = [icons[n] for n in sizes] + [icons[n].resize((n * z, n * z), Image.NEAREST) for n, z in zoom.items()]
row_h = max(c.height for c in cols) + 2 * gap
width = sum(c.width for c in cols) + gap * (len(cols) + 1)
sheet = Image.new("RGBA", (width, row_h * len(backgrounds)))
for r, bg in enumerate(backgrounds):
    band = Image.new("RGBA", (width, row_h), bg + (255,))
    x = gap
    for c in cols:
        band.alpha_composite(c, (x, (row_h - c.height) // 2))
        x += c.width + gap
    sheet.paste(band, (0, r * row_h))
ImageDraw.Draw(sheet)
sheet.convert("RGB").save(out)
print("sheet", out, sheet.size)

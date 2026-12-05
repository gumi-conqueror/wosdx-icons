# 生成 4:3 的“蓝天绿丘”屏幕贴图（XP 复古怀旧风），纯 Pillow
import math, sys, os
from PIL import Image, ImageDraw, ImageFilter
W, H = 1024, 768
out = sys.argv[1] if len(sys.argv) > 1 else "bliss.png"
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / (H * 0.6)
    t = min(1.0, t)
    top, hor = (28, 108, 222), (172, 214, 248)
    c = tuple(int(top[i] + (hor[i] - top[i]) * t ** 1.3) for i in range(3))
    d.line([(0, y), (W, y)], fill=c)
# 云
clouds = Image.new("L", (W, H), 0)
cd = ImageDraw.Draw(clouds)
for cx, cy, rx, ry in [(230,170,150,34),(330,140,120,40),(180,200,130,26),(640,110,160,30),(760,140,110,34),
                       (560,215,120,22),(880,230,120,24),(90,100,90,22)]:
    cd.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=235)
clouds = clouds.filter(ImageFilter.GaussianBlur(22))
img = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), img, clouds)
# 远山 + 主丘 + 前丘
def hill(ytop, c_top, c_bot, blur_hi=True):
    global img
    pts = [(x, ytop(x)) for x in range(0, W + 1, 4)] + [(W, H), (0, H)]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    grad = Image.new("RGB", (W, H))
    gd = ImageDraw.Draw(grad)
    y0 = int(min(ytop(x) for x in range(0, W, 8)))
    for y in range(H):
        t = max(0.0, min(1.0, (y - y0) / (H - y0)))
        gd.line([(0, y), (W, y)], fill=tuple(int(c_top[i] + (c_bot[i] - c_top[i]) * t) for i in range(3)))
    img = Image.composite(grad, img, mask)
hill(lambda x: H*(0.50 + 0.05*math.sin(x/W*math.pi*2.3 + 1.0)), (110, 170, 90), (70, 130, 50))
hill(lambda x: H*(0.56 + 0.11*math.cos(x/W*math.pi*1.05 + 0.15)), (150, 215, 40), (40, 120, 10))
hill(lambda x: H*(0.84 + 0.05*math.sin(x/W*math.pi*2 + 2.2)), (70, 160, 20), (20, 80, 5))
img = img.filter(ImageFilter.GaussianBlur(0.8))
img.save(out)
print("ok", out)

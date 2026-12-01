#!/usr/bin/env python3
"""يولّد icon.png جميلاً بحجم 512x512"""
from PIL import Image, ImageDraw

SIZE = 512
img = Image.new('RGB', (SIZE, SIZE), (10, 15, 40))
d = ImageDraw.Draw(img)

# خلفية متدرجة (تأثير سينمائي)
for y in range(SIZE):
    r = int(8 + (y / SIZE) * 40)
    g = int(12 + (y / SIZE) * 90)
    b = int(50 + (y / SIZE) * 160)
    d.line([(0, y), (SIZE, y)], fill=(r, g, b))

# أيقونة WiFi متوهجة
d.arc([96, 96, 416, 416], start=200, end=340, fill=(0, 200, 255), width=34)
d.arc([156, 156, 356, 356], start=200, end=340, fill=(0, 220, 255), width=32)
d.arc([216, 216, 296, 296], start=200, end=340, fill=(0, 240, 255), width=30)
d.ellipse([238, 378, 274, 414], fill=(0, 255, 200))

# نص
try:
    from PIL import ImageFont
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
except Exception:
    font = None
d.text((SIZE // 2, 470), "FINDER", fill=(220, 240, 255), anchor="mm", font=font)

img.save("icon.png")
print("✅ تم إنشاء icon.png")

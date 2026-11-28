"""Favicons from the UBS logo emblem (left part of the logo, before the letters).

    python3 tools/make_favicon.py
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')
logo = Image.open(os.path.join(DOCS, 'assets/img/37376665-logo_ubs_new-2.png')).convert('RGBA')
a = logo.getchannel('A').point(lambda v: 255 if v > 40 else 0)
# the emblem ends at the first fully empty column after the left shapes
# (only the upper part is scanned: the lines under the company name reach the emblem's tip)
cols = [any(a.getpixel((x, y)) for y in range(int(logo.height * 0.6))) for x in range(logo.width)]
x = 0
while not cols[x]:
    x += 1
while cols[x]:
    x += 1
emblem = logo.crop((0, 0, x, logo.height))
# drop the start of the name lines that sit right of the emblem's lower part
emblem.paste((0, 0, 0, 0), (x - 12, int(logo.height * 0.6), x, logo.height))
emblem = emblem.crop(emblem.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())


def square(size, pad, bg=None):
    canvas = Image.new('RGBA', (size, size), bg or (0, 0, 0, 0))
    inner = size - 2 * pad
    e = emblem.copy()
    e.thumbnail((inner, inner), Image.LANCZOS)
    canvas.paste(e, ((size - e.width) // 2, (size - e.height) // 2), e)
    return canvas


big = square(256, 8)
big.save(os.path.join(DOCS, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
square(32, 1).save(os.path.join(DOCS, 'favicon-32.png'))
square(180, 22, (255, 255, 255, 255)).convert('RGB').save(os.path.join(DOCS, 'apple-touch-icon.png'))
square(192, 20, (255, 255, 255, 255)).save(os.path.join(DOCS, 'icon-192.png'))
square(512, 56, (255, 255, 255, 255)).save(os.path.join(DOCS, 'icon-512.png'))
print('emblem', emblem.size)

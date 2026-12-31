"""Thumbnail: WORK/thumb_raw.png + big text -> WORK/thumb.jpg. usage: python3 thumb.py "LINE ONE" "LINE TWO" """
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('WORK', '/home/claude/work')
font = [os.path.join(HERE, '..', 'template', 'capfont', f) for f in os.listdir(os.path.join(HERE, '..', 'template', 'capfont')) if f.endswith(('.ttf', '.otf'))][0]
im = Image.open(f'{W}/thumb_raw.png').convert('RGB'); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.12)
d = ImageDraw.Draw(im); lines = sys.argv[1:] or ['1,000 CHAINS']; y = im.height - 40 - sum((120 if i == 0 else 84) + 8 for i in range(len(lines)))
for i, t in enumerate(lines):
    size = 120 if i == 0 else 84; f = ImageFont.truetype(font, size)
    x = im.width - d.textlength(t, font=f) - 40
    d.text((x, y), t, font=f, fill=(255, 210, 47) if i == 0 else (255, 255, 255), stroke_width=12, stroke_fill=(10, 8, 6)); y += size + 8
im.save(f'{W}/thumb.jpg', quality=92); print('thumb', im.size)

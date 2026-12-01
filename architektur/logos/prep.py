"""Remove the white background of a logo (white -> transparent), trim it and save as PNG.
Usage: python logos/prep.py <input> <name>"""
import sys
from PIL import Image
src, name = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA'); px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]; m = min(r, g, b)
        if m > 245: px[x, y] = (r, g, b, 0)
        elif m > 200 and max(r, g, b) - m < 20: px[x, y] = (r, g, b, int((255 - m) / 55 * 255))
im = im.crop(im.getbbox())
out = Image.new('RGBA', (im.width + 16, im.height + 16), (0, 0, 0, 0)); out.paste(im, (8, 8))
out.thumbnail((800, 800))
out.save(f'logos/{name}.png'); print(name, out.size)

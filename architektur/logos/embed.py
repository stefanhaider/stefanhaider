"""Bettet alle PNGs aus logos/ als IMG-Objekt in cloud-data-platform-vision.html ein."""
import base64, json, glob, os, re
from PIL import Image
p = 'cloud-data-platform-vision.html'; s = open(p).read()
img = {}
for f in sorted(glob.glob('logos/*.png')):
    im = Image.open(f)
    img[os.path.splitext(os.path.basename(f))[0]] = {'src': 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode(), 'w': im.width, 'h': im.height}
s = re.sub(r"const IMG=\{.*?\};\n", lambda m: 'const IMG=' + json.dumps(img) + ';\n', s, count=1, flags=re.S)
open(p, 'w').write(s); print('eingebettet:', ', '.join(img))

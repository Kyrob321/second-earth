# Cuts the game's own people out of two green-backed pictures of them (four in each) for the shop windows: game/assets/shoppers.webp
#   python3 tools/pack_shoppers.py a.jpg b.jpg
import sys, os
import numpy as np
from PIL import Image
CW, CH = 256, 576


def blur(q, r):
    n = 2 * r + 1
    for ax in (0, 1):
        w = [(0, 0)] * 3; w[ax] = (r + 1, r); s = np.cumsum(np.pad(q, w), axis=ax)
        q = (np.take(s, range(n, s.shape[ax]), ax) - np.take(s, range(0, s.shape[ax] - n), ax)) / n
    return q


out = Image.new('RGBA', (CW * 8, CH))
for k, f in enumerate(sys.argv[1:3]):
    im = Image.open(f).convert('RGB'); w = im.width // 4
    for j in range(4):
        c = np.asarray(im.crop((j * w, 0, (j + 1) * w, im.height))).astype(float) / 255
        g = c[..., 1] - np.maximum(c[..., 0], c[..., 2]); a = 1 - np.clip((g - .06) / .5, 0, 1)
        c[..., 1] = np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2]) * 1.05)  # no green edge
        p = np.dstack([c * a[..., None], a])
        ch = [Image.fromarray(p[..., i].astype('float32')).resize((CW, CH), Image.LANCZOS) for i in range(4)]
        # colour spreads out under the clear parts, so small copies have no dark rim
        q = np.dstack([np.asarray(x) for x in ch]); acc = q.copy()
        for r in (4, 12, 40):
            b = blur(q, r); acc += b * np.clip(1 - acc[..., 3:4], 0, 1) * .999
        rgb = acc[..., :3] / np.maximum(acc[..., 3:4], 1e-4)
        rgba = np.dstack([np.clip(rgb, 0, 1), np.clip(q[..., 3], 0, 1)])
        out.paste(Image.fromarray((rgba * 255).round().astype('uint8'), 'RGBA'), ((k * 4 + j) * CW, 0))
p = os.path.join(os.path.dirname(__file__), '..', 'game', 'assets', 'shoppers.webp'); out.save(p, quality=84, method=6, exact=True); print(os.path.getsize(p))

"""Packs the upstairs rooms: back walls to game/assets/homes.jpg (4 across, 3 down); people at the glass and windowsill things to game/assets/homes_f.webp (8 + 8).
Run: python3 tools/pack_homes.py <folder from blender/homes.py> <people a.jpg> <people b.jpg>   (the two people pictures come from tools/window_people_page.js)"""
import sys, os
import numpy as np
from PIL import Image
sys.argv, D = [sys.argv[0]], sys.argv[1:]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game', 'assets')
def blur(q, r):
    n = 2 * r + 1
    for ax in (0, 1):
        w = [(0, 0)] * 3; w[ax] = (r + 1, r); s = np.cumsum(np.pad(q, w), axis=ax)
        q = (np.take(s, range(n, s.shape[ax]), ax) - np.take(s, range(0, s.shape[ax] - n), ax)) / n
    return q
def bleed(q):  # colour spreads out under the clear parts, so small copies have no dark rim
    acc = q.copy()
    for r in (4, 12, 40): acc += blur(q, r) * np.clip(1 - acc[..., 3:4], 0, 1)
    return Image.fromarray((np.dstack([np.clip(acc[..., :3] / np.maximum(acc[..., 3:4], 1e-4), 0, 1), np.clip(q[..., 3], 0, 1)]) * 255).round().astype('uint8'))
def size(p, w, h): return np.dstack([np.asarray(Image.fromarray(p[..., i].astype('float32')).resize((w, h), Image.LANCZOS)) for i in range(4)])
B = Image.new('RGB', (2048, 1056))
for i in range(12): B.paste(Image.open(f'{D[0]}/r{i}.png').convert('RGB').resize((512, 352), Image.LANCZOS), (i % 4 * 512, i // 4 * 352))
F = Image.new('RGBA', (2048, 624))
for k in (0, 1):  # each person stands 2.16 m tall in the picture; keep 0.70 to 2.10 m above the floor
    im = Image.open(D[1 + k]).convert('RGB'); w = im.width // 4; top = 0; bot = round(im.height * 1.40 / 2.16)
    for j in range(4):
        c = np.asarray(im.crop((j * w, top, (j + 1) * w, bot))).astype(float) / 255
        g = c[..., 1] - np.maximum(c[..., 0], c[..., 2]); a = 1 - np.clip((g - .06) / .5, 0, 1)
        c[..., 1] = np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2]) * 1.05)
        F.paste(bleed(size(np.dstack([c * a[..., None], a]), 256, 368)), ((k * 4 + j) * 256, 0))
for i in range(8):
    p = np.asarray(Image.open(f'{D[0]}/s{i}.png').convert('RGBA')).astype(float) / 255; p[..., :3] *= p[..., 3:4]; p[:4, :, :] = 0; p[:, :3, :] = 0; p[:, -3:, :] = 0
    F.paste(bleed(p), (i * 256, 368))
B.save(A + '/homes.jpg', quality=86); F.save(A + '/homes_f.webp', quality=84, method=6, exact=True)
print([os.path.getsize(A + f) // 1024 for f in ('/homes.jpg', '/homes_f.webp')], 'KB')

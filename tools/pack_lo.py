# Makes the phone copies of the game's pictures in game/assets/lo/.
# Phones load these instead of the full pictures (materials.js, tex), so they never decode a 4096-pixel picture
# and the graphics memory stays small enough for an iPhone. Run it again after changing any picture:
#   python3 tools/pack_lo.py
import os
from PIL import Image

A = os.path.join(os.path.dirname(__file__), '..', 'game', 'assets')
O = os.path.join(A, 'lo')
# longest side for each picture on a phone. Everything else gets 1024.
BIG = {'earth_day.jpg': 2048, 'earth_pack.jpg': 2048, 'people.jpg': 2048, 'shops.jpg': 1536, 'shops_f.webp': 1536, 'autos.jpg': 1536}
FILES = ['autos.jpg', 'autos_m.png', 'bus.jpg', 'bus_m.png', 'flyers.jpg', 'flyers_m.png', 'noise.png', 'ship.jpg', 'ship_m.png',
         'shops.jpg', 'shops_f.webp', 'homes.jpg', 'homes_f.webp', 'people.jpg', 'people_m.png', 'earth_day.jpg', 'earth_pack.jpg', 'wreck.png', 'wreck_n.png']
for k in ['red_brick', 'factory_brick', 'brick_wall_003', 'brick_wall_10', 'concrete_wall_008', 'asphalt_02', 'concrete_pavement', 'concrete_debris']:
    FILES += [f'ph/{k}_diff.jpg', f'ph/{k}_nor.jpg', f'ph/{k}_arm.jpg']


def side(f):
    if f.startswith('ph/'):  # the road and pavement are right under the camera, so they keep more detail than the walls
        return 256 if f.endswith('_arm.jpg') else 1024 if ('asphalt' in f or 'pavement' in f or 'debris' in f) else 512
    return BIG.get(f, 1024)


os.makedirs(os.path.join(O, 'ph'), exist_ok=True)
for f in FILES:
    im = Image.open(os.path.join(A, f))
    m = side(f)
    k = min(1, m / max(im.size))
    if k < 1:
        im = im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))), Image.LANCZOS)
    out = os.path.join(O, f)
    if f.endswith('.jpg'):
        im.convert('RGB').save(out, quality=90 if '_nor' in f or '_m' in f else 86, optimize=True, progressive=False)
    elif f.endswith('.webp'):
        im.save(out, quality=88, method=6)
    else:
        im.save(out, optimize=True)
    print(f'{f:32s} {im.size[0]}x{im.size[1]} {os.path.getsize(out) / 1e3:.0f} kB')

# The logo, cut from its white page, and every icon made from it. The art itself is never changed, only cropped, sized and set on a backing.
# python3 tools/logo.py <the original picture>
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage as nd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); im = Image.open(sys.argv[1]).convert('RGB'); a = np.asarray(im).astype(float); N = a.shape[0]
# the page is whatever is near white and joined to a corner
near = a.min(2) > 205; lab, _ = nd.label(near); page = np.zeros((N, N), bool)
for y, x in ((0, 0), (0, N - 1), (N - 1, 0), (N - 1, N - 1)):
    if lab[y, x]: page |= lab == lab[y, x]
page = nd.binary_fill_holes(page | ~nd.binary_fill_holes(~page)); inner = nd.binary_erosion(nd.binary_opening(~page, iterations=3), iterations=5)
soft = np.clip(nd.gaussian_filter(inner.astype(float), 1.4), 0, 1)
# colour just outside the cut comes from the steel just inside it, so no white can bleed in
_, (iy, ix) = nd.distance_transform_edt(~nd.binary_erosion(inner, iterations=3), return_indices=True); steel = a[iy, ix]; rgb = np.where(nd.binary_erosion(inner, iterations=3)[..., None], a, steel)
cut = Image.fromarray(np.dstack([rgb, soft * 255]).round().astype('uint8'), 'RGBA'); full = Image.new('RGB', (N, N), (40, 41, 43)); full.paste(cut, (0, 0), cut)
def size(i, n):  # shrink with the clear parts weighed properly
    if i.mode != 'RGBA': return i.resize((n, n), Image.LANCZOS)
    f = np.asarray(i).astype('float32'); al = f[..., 3:] / 255; p = [Image.fromarray(c).resize((n, n), Image.LANCZOS) for c in (*np.moveaxis(f[..., :3] * al, 2, 0), al[..., 0])]; q = np.stack([np.asarray(x) for x in p], 2); A = np.clip(q[..., 3:], 0, 1); return Image.fromarray(np.dstack([np.clip(q[..., :3] / np.maximum(A, 1e-4), 0, 255), A[..., 0] * 255]).round().astype('uint8'), 'RGBA')
def save(i, f, **k): i.save(os.path.join(R, f), **k); print(f, i.size, os.path.getsize(os.path.join(R, f)))
save(size(cut, 768), 'assets/logo.webp', quality=90, method=6)
for n in (512, 192): save(size(cut, n), f'icons/icon-{n}.png', optimize=True)
save(size(full, 180), 'icons/apple-touch-icon.png', optimize=True)  # iPhones round the corners themselves and show clear parts as black
# Android may cut a circle: all of the frame stays inside the middle four fifths, on the logo's own rock, softened
rock = im.crop((int(N * .06), int(N * .06), int(N * .94), int(N * .94))).resize((512, 512), Image.LANCZOS).filter(ImageFilter.GaussianBlur(26)); rock = ImageEnhance.Brightness(rock).enhance(.42); k = size(cut, 326); rock.paste(k, (93, 93), k); save(rock, 'icons/icon-maskable-512.png', optimize=True)
# in a browser tab the words would be a smudge, so the tab gets the shield alone
s = int(N * .60); x0 = int(N * .5 - s / 2); y0 = int(N * .118); f = im.crop((x0, y0, x0 + s, y0 + s)); m = Image.new('L', (1024, 1024), 0)
from PIL import ImageDraw
ImageDraw.Draw(m).rounded_rectangle((0, 0, 1023, 1023), 190, fill=255); f = f.resize((1024, 1024), Image.LANCZOS).convert('RGBA'); f.putalpha(m); save(size(f, 64), 'icons/favicon.png', optimize=True)

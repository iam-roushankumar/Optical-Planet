"""Make front-view overlays from the shop's own supplier photographs."""
from PIL import Image, ImageDraw
import numpy as np

from frames import by_key, display_order


# Left/right limits and brow-line heights, in percent of catalogue photo width.
# The brow mask removes the open temples visible above each front-facing rim.
OPTICAL_BROWS = {
    '9500': (3, 95, [20.0, 18.8, 18.9, 20.0, 23.7, 24.4], 46),
    '9502': (4, 96, [15.3, 14.6, 14.7, 16.2, 20.2, 21.3], 44),
    '9503': (4, 95, [14.7, 13.0, 13.6, 15.0, 19.2, 19.8], 41),
    '9519': (4, 97, [15.3, 14.7, 14.9, 16.2, 20.2, 21.6], 45),
    '9522': (9, 92, [12.8, 12.3, 12.2, 13.3, 16.3, 17.3], 37),
    '9523': (6, 94, [16.3, 15.2, 15.2, 16.4, 20.3, 21.0], 43),
    '9524': (8, 91, [8.5, 6.7, 5.8, 7.1, 11.7, 13.4], 33),
    '9526': (4, 94, [15.7, 14.6, 14.8, 16.1, 20.0, 21.3], 42),
    '9532': (7, 93, [15.0, 14.5, 14.6, 15.6, 19.0, 19.8], 40),
}

# Horizontal span from the outside edge of the left lens opening to the
# outside edge of the right opening, as a fraction of each trimmed overlay.
LENS_OPENING_SPAN = {
    '9500': .8765, '9502': .8766, '9503': .8770, '9519': .8745,
    '9522': .8918, '9523': .8757, '9524': .8720, '9526': .8599,
    '9532': .8784,
}


def estimated_front_mm(model):
    span = LENS_OPENING_SPAN.get(model['code'])
    if not span or not model.get('size'):
        return None
    lens, bridge, _temple = model['size']
    return (2 * lens + bridge) / span


def optical_front(source, model):
    rgb = np.asarray(source.convert('RGB'), dtype=float)
    left, right, brow, bottom = OPTICAL_BROWS[model['code']]
    width = source.width / 100
    # Preserve coloured rims, including the pale green acetate, while making
    # the printed white ground and the clear lens interiors transparent.
    strength = 255 - rgb.min(axis=2)
    alpha = np.clip((strength - 16) / 70, 0, 1)
    x = (np.arange(source.width) / width - left) / (right - left)
    edge = np.interp(np.minimum(x, 1-x), [0, .12, .24, .34, .45, .5], brow)
    rows = np.arange(source.height)[:, None] / width
    alpha *= (rows >= edge - .6) & (rows < bottom)
    alpha[:, (x < 0) | (x > 1)] = 0
    # Discard detached temple tips above the brow while keeping thin rims.
    support = Image.fromarray(((alpha > 0) | (rows > edge + 2)).astype('uint8')).copy()
    ImageDraw.floodfill(support, (source.width // 2, source.height - 1), 2)
    alpha *= np.asarray(support) == 2
    colour = 255 - (255 - rgb) / np.maximum(alpha[:, :, None], .01)
    result = Image.fromarray(np.dstack((colour.clip(0, 255), alpha * 255)).astype('uint8'))
    return result.crop(result.getbbox())


# For angled sunglasses, trace the nearer lens, the bridge and the hinge in
# the original photo, then rectify and mirror that half to approximate the front.
# Coordinates use the width and origin of each model's catalogue crop.
SUN_FRONTS = {
    'montblanc-0254': (
        [(28,49.6),(32,49.9),(36,50.1),(43,51.4),(53,54.2),(60.3,56.7),(60.3,64.3),
         (58,65.6),(56.5,69.5),(54.5,75),(52.2,78.2),(49.6,79.6),(45.7,79.3),
         (40.5,77.6),(36.8,75.3),(34.4,71.8),(32.3,65.5),(30.6,58),(29,55.8),(28,55.4)],
        (28,49.4,60.3,57,26.4)),
    'marc-jacobs-300': (
        [(32.2,50.3),(35.5,50.2),(37.2,49.7),(40.3,49.5),(45.2,50.1),(52,52.2),
         (61.6,56.3),(61.6,60.3),(58.7,61.0),(58.1,64.1),(57.1,72.7),(56.3,75.5),
         (54.0,77.0),(50.0,76.6),(44.2,74.8),(40.1,72.7),(37.5,69.7),(35.5,63.5),
         (34.0,55.5),(32.2,54.1)], (32.2,49.6,61.6,56.0,23.9)),
    'tom-ford-0278': (
        [(31.6,25.5),(36,25.8),(39.5,26.5),(44.5,27.6),(48.5,29.0),(53,32.2),(55.3,35.4),
         (55.1,39.6),(54.4,45.5),(53.2,49.3),(51.1,51.4),(47.4,52.1),(43,51.2),
         (39.2,49.1),(36.0,46.1),(33.5,40.7),(32.6,33.6),(31.6,32.1),
         (31.6,30.7),(33.2,30.8),(34.7,28.6),(31.6,27.4)], (31.6,25.3,55.3,34.2,20.8)),
}


def sun_front(original, model):
    outline, (left, top, right, outer_top, depth) = SUN_FRONTS[model['key']]
    with Image.open(original / 'images/optimised' / f'photo-{model["photo"]}.webp') as original_photo:
        x0, y0, x1, _ = model['crop']
        unit = (x1 - x0) * original_photo.width / 100
        x0, y0 = x0 * original_photo.width, y0 * original_photo.height
        front = original_photo.convert('RGBA')
    mask = Image.new('L', front.size)
    ImageDraw.Draw(mask).polygon([(x0+x*unit, y0+y*unit) for x,y in outline], fill=255)
    front.putalpha(mask)
    w, h = 310, 232
    transform = ((right-left)*unit/w, 0, x0+left*unit,
                 (outer_top-top)*unit/w, depth*unit/h, y0+top*unit)
    half = front.transform((w,h), Image.Transform.AFFINE, transform, Image.Resampling.BICUBIC)
    result = Image.new('RGBA', (w*2,h))
    result.paste(half.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (0,0))
    result.paste(half,(w,0))
    return result.crop(result.getbbox())


def make_overlays(site):
    folder = site / 'images/try-on'
    folder.mkdir(exist_ok=True)
    for key in display_order:
        model = by_key[key]
        if model['kind'] == 'Optical':
            with Image.open(site / 'images/catalogue' / (key + '.webp')) as source:
                overlay = optical_front(source, model)
        else:
            overlay = sun_front(site, model)
        clear, solid = overlay.getchannel('A').getextrema()
        if clear != 0 or solid < 64:
            raise ValueError(f'{key} needs both a transparent background and a visible frame')
        overlay.save(folder / (key + '.webp'), lossless=True, method=6)

"""Draw the lantern through one complete eight-frame running stride."""

from math import cos, radians, sin

from PIL import Image, ImageDraw


# Base drawing, wrist from the foot pivot, lantern swing, torso dip, hair
# follow-through and trailing foot travel. Positive foot travel lifts the heel.
LANTERN_STRIDE = (
    ('run1', -42, -78, -12,  0,  0, -2),
    ('run1', -39, -76,  -5,  2,  4,  8),
    ('run2', -36, -78,   4,  0,  6,  5),
    ('run2', -39, -84,  11, -2,  2, -3),
    ('run3', -43, -85,  13,  0, -2, -2),
    ('run3', -44, -83,   7,  1, -5,  7),
    ('run4', -46, -82,  -3,  0, -6,  4),
    ('run4', -44, -79, -11, -1, -3, -3),
)


def lantern_in_hand(pose, wrist_x, wrist_y, swing, *, casing_only=False):
    sprite, ax, ay = pose
    pad = 24
    size = sprite.width + 2 * pad, sprite.height
    art = Image.new('RGBA', size)
    layer = Image.new('RGBA', (size[0] * 3, size[1] * 3))
    draw = ImageDraw.Draw(layer)
    angle = radians(swing)
    c, s = cos(angle), sin(angle)

    def points(coords):
        return [(3 * (ax + pad + wrist_x + x*c - y*s),
                 3 * (ay + wrist_y + x*s + y*c)) for x, y in coords]

    ink = '#1d1a23'
    brass = '#796045'
    # The loop sits inside the mitt. Both casing and window swing from it.
    handle = [(-3, -8), (3, -5), (6, 2), (3, 11), (-8, 11), (-11, 4), (-8, -4), (-3, -8)]
    if not casing_only:
        draw.line(points(handle), fill=ink, width=13, joint='curve')
        draw.line(points(handle), fill=brass, width=5, joint='curve')
    draw.polygon(points([(-18, 15), (-14, 10), (1, 6), (9, 13), (9, 39), (4, 44),
                         (-16, 43), (-19, 38)]), fill='#48352d', outline=ink, width=8)
    draw.polygon(points([(-15, 17), (-2, 14), (-2, 37), (-15, 38)]), fill='#a87e52', outline=ink, width=5)
    draw.polygon(points([(1, 15), (6, 14), (6, 36), (1, 39)]), fill='#b18352', outline=ink, width=5)
    draw.polygon(points([(-13, 19), (-5, 17), (-5, 34), (-13, 35)]), fill='#efb768')
    draw.polygon(points([(-12, 28), (-10, 25), (-9, 20), (-6, 27), (-7, 33), (-11, 33)]), fill='#ffecaa')
    draw.line(points([(-16, 39), (-2, 39), (7, 37)]), fill='#9a7955', width=5)
    draw.line(points([(-15, 14), (-2, 11), (5, 12)]), fill='#ae895c', width=5)

    if casing_only:
        return layer.crop(layer.getbbox())
    art.alpha_composite(sprite, (pad, 0))
    metal = layer.resize(size, Image.Resampling.LANCZOS)
    art.alpha_composite(metal)
    # Restore the original mitten over the loop at the point of contact.
    glove = Image.new('L', layer.size)
    ImageDraw.Draw(glove).polygon(points([(-16, -18), (8, -18), (8, -4),
                                           (4, 0), (-7, 2), (-15, -2)]), fill=255)
    foreground = Image.new('RGBA', size)
    foreground.alpha_composite(sprite, (pad, 0))
    art = Image.composite(foreground, art, glove.resize(size, Image.Resampling.LANCZOS))
    bounds = art.getbbox()
    return art.crop(bounds), ax + pad - bounds[0], ay - bounds[1]

"""Paint the dream nail and the arm that carries it through the charge."""

from math import cos, radians, sin

from PIL import Image, ImageDraw


def clear_rear_mitten(pose):
    sprite, ax, ay = pose
    art = sprite.copy()
    # The bare slash drawing already has a fist. Clear its loose outer edge
    # so the new sleeve can meet the moving wrist.
    ImageDraw.Draw(art).polygon([(ax+x, ay+y) for x, y in
                                 ((49, -94), (86, -92), (90, -53),
                                  (48, -54), (44, -64), (46, -77))], fill=(0, 0, 0, 0))
    return art, ax, ay


def draw_dream_nail(pose, grip, tilt, projection, behind):
    sprite, ax, ay = pose
    pad = 125
    size = sprite.width + 2*pad, sprite.height + 40
    art = Image.new('RGBA', size)
    layer = Image.new('RGBA', (size[0]*3, size[1]*3))
    draw = ImageDraw.Draw(layer)
    px, py = ax + pad, ay + 20
    gx, gy = grip
    shoulder = (28, -103) if behind else (-7, -106)
    direction = 1 if gx >= shoulder[0] else -1
    palm = gx - 13*direction, gy + 2
    ink = '#181722'

    def point(x, y):
        return 3*(px+x), 3*(py+y)

    sx, sy = shoulder
    mx, my = palm
    elbow = (sx + .60*(mx-sx), max(sy, my)+4)
    arm = [point(*shoulder), point(*elbow), point(*palm)]
    draw.line(arm, fill=ink, width=65, joint='curve')
    draw.line(arm, fill='#47424d', width=48, joint='curve')
    draw.line([point(sx, sy-4), point(elbow[0], elbow[1]-5), point(mx, my-4)],
              fill='#65606c', width=9, joint='curve')

    def hand_oval(x, y, rx, ry):
        return (*point(x-rx, y-ry), *point(x+rx, y+ry))

    draw.ellipse(hand_oval(mx, my, 11, 10), fill='#39343f', outline=ink, width=8)
    draw.ellipse(hand_oval(mx-2, my-2, 5, 4), fill='#4c4653')
    draw.line([point(mx, my), point(gx, gy)], fill='#b5a5bb', width=11)

    a = radians(tilt)
    c, s = cos(a), sin(a)

    def metal(x, y):
        return point(gx+x*c-y*s, gy+x*s+y*c)

    if projection:
        edge = [metal(5, -5), metal(13, -8), metal(25, -5), metal(projection, 0),
                metal(25, 5), metal(13, 8), metal(5, 5)]
        draw.polygon(edge, fill='#b687b0')
        draw.polygon([metal(9, -3), metal(projection-2, 0), metal(9, 3)], fill='#f5d9ea')

    # A small setting catches the pink charge; its center is the effect anchor.
    draw.ellipse(hand_oval(gx, gy, 12, 11), fill='#302737', outline=ink, width=7)
    draw.ellipse(hand_oval(gx, gy, 9, 8), outline='#cdb5cd', width=5)
    draw.polygon([metal(0, -5), metal(4, 0), metal(0, 5), metal(-4, 0)], fill='#e8c9df')
    draw.ellipse(hand_oval(gx, gy, 1.6, 1.6), fill='#fbebf2')
    weapon = layer.resize(size, Image.Resampling.LANCZOS)
    if behind:
        art.alpha_composite(weapon)
    art.alpha_composite(sprite, (pad, 20))
    if not behind:
        art.alpha_composite(weapon)
    bounds = art.getbbox()
    return art.crop(bounds), px - bounds[0], py - bounds[1]

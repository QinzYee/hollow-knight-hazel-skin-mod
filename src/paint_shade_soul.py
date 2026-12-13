"""Paint Shade Soul's dark jelly, green flame strands and casting flash."""

from math import sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt

from paint_shriek import curve
from paint_shadow_dash import strand_matte


TAIL_STRANDS = (
    ((.07, (.18,.35), ((.30,.30),(.39,.40),(.55,.43))),),
    ((.07, (.19,.64), ((.35,.66),(.49,.56),(.68,.57))),),
    ((.09, (.21,.24), ((.42,.04),(.49,.38),(.69,.34))),
     (.10, (.24,.60), ((.37,.76),(.48,.61),(.63,.68)))),
    ((.10, (.20,.39), ((.41,.18),(.49,.48),(.69,.45))),
     (.08, (.27,.77), ((.40,.65),(.48,.79),(.62,.72)))),
    ((.10, (.19,.33), ((.31,.48),(.55,.18),(.70,.31))),
     (.08, (.24,.56), ((.43,.43),(.43,.72),(.65,.66)))),
    ((.08, (.22,.25), ((.40,.46),(.46,.31),(.68,.35))),
     (.10, (.23,.78), ((.38,.71),(.51,.57),(.62,.67)))),
)


def shade_soul(original, bounds, beat):
    pixels = np.array(original)
    height, width = pixels.shape[:2]
    left, bottom, right, top = bounds
    yy, xx = np.mgrid[:height, :width]
    x = left + (xx+.5)*(right-left)/width
    y = top - (yy+.5)*(top-bottom)/height
    alpha = pixels[:, :, 3] / 255
    low = pixels[:, :, :3].astype(np.float32).min(axis=2) / 255
    depth = distance_transform_edt(np.pad(alpha > .55, 1))[1:-1, 1:-1]
    # Keep the ink chest and violet belly. The light skims the translucent
    # shoulder of the gel and exits in two colored veins behind it.
    crown = np.exp(-((x-1.34)/.93)**2 - ((y-.37)/.21)**2) * (.25+.75*alpha)
    ridge = np.exp(-((depth-6.0)/4.0)**2) * crown * .61
    belly = np.exp(-((x-1.60)/.72)**2 - ((y+.31)/.29)**2)
    rgb = np.array((9, 7, 17)) + np.minimum(low,.22)[:, :, None]*(15, 9, 27)
    rgb += crown[:, :, None]*(15, 26, 20) + belly[:, :, None]*(14, 9, 24)
    rgb = rgb*(1-ridge[:, :, None]) + (97, 166, 135)*ridge[:, :, None]
    for track, shade in zip(TAIL_STRANDS[beat], ((100, 158, 127),(48, 96, 79))):
        strand = strand_matte(original.size, track, feather=.075)
        rgb = rgb*(1-strand) + shade*strand
    pixels[:, :, :3] = np.rint(rgb)
    canvas = Image.fromarray(pixels)

    scale = 3
    marks = Image.new('RGBA', (width*scale,height*scale))
    draw = ImageDraw.Draw(marks)
    eye_light = Image.new('RGBA', marks.size)
    glow = ImageDraw.Draw(eye_light)

    def point(pair):
        px, py = pair
        return ((px-left)/(right-left)*marks.width, (top-py)/(top-bottom)*marks.height)

    def polygon(painter, points, fill):
        painter.polygon([point(p) for p in points], fill=fill)

    bob = .018*sin(beat*1.35)
    for cx, cy, sx, sy in ((1.87, -.06+bob, 1.0, 1.0), (2.23, -.04+bob, .57, .91)):
        socket = curve((-.20,.13), ((-.06,.16),(.03,.07),(.12,.03)),
                       ((.14,-.11),(.075,-.26),(-.046,-.25)),
                       ((-.15,-.21),(-.21,-.02),(-.20,.13)))
        polygon(draw, [(cx+sx*dx,cy+sy*dy) for dx,dy in socket], '#09251f')
        polygon(glow, [(cx+.78*sx*dx,cy+.78*sy*dy) for dx,dy in socket], (114, 208, 158, 246))
        polygon(glow, [(cx+.48*sx*dx,cy+.60*sy*dy) for dx,dy in socket], (218, 250, 227, 255))

    frown = curve((1.98,-.37), ((2.03,-.29),(2.10,-.30),(2.15,-.33)),
                   ((2.11,-.37),(2.08,-.35),(1.98,-.37)))
    polygon(draw, frown, '#456459')
    # One small dark cherry on the curled crest echoes the ordinary jelly.
    crest = curve((1.25,.36), ((1.33,.46),(1.50,.45),(1.59,.39)),
                  ((1.67,.47),(1.79,.43),(1.83,.38)))
    draw.line([point(p) for p in crest], fill='#6c8374', width=8)
    draw.line([point(p) for p in crest], fill='#9eb29c', width=3)
    draw.ellipse((point((1.48,.49+bob)), point((1.64,.35+bob))),fill='#8d4e62',outline='#321d31',width=3)
    draw.line([point((1.57,.48+bob)),point((1.63,.535+bob))],fill='#969688',width=3)
    draw.ellipse((point((1.50,.452+bob)), point((1.55,.416+bob))),fill='#c58388')

    canvas.alpha_composite(marks.resize(canvas.size, Image.Resampling.LANCZOS))
    glow_down = eye_light.resize(canvas.size, Image.Resampling.LANCZOS)
    canvas.alpha_composite(glow_down.filter(ImageFilter.GaussianBlur(3.3)))
    canvas.alpha_composite(glow_down)
    canvas.putalpha(original.getchannel('A'))
    return canvas


def shade_blast(original, beat):
    pixels = np.array(original)
    alpha = pixels[:, :, 3].astype(np.float32)/255
    depth = distance_transform_edt(np.pad(alpha > .30, 1))[1:-1, 1:-1]
    y, x = np.ogrid[:original.height, :original.width]
    strands = (.5+.5*np.sin(.12*y+.09*x-.9*beat))**2
    green = np.exp(-((depth-4.0)/4.1)**2) * alpha**.56 * (.16+.71*strands)
    black = np.array((10, 7, 17)) + alpha[:, :, None]*(11, 10, 24)
    pixels[:, :, :3] = np.rint(black*(1-green[:, :, None]) + (119, 189, 153)*green[:, :, None])
    return Image.fromarray(pixels)

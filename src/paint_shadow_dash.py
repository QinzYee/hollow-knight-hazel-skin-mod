"""Draw the dark body and alternating black and green ribbons for Shade Cloak."""

from math import sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_fill_holes, distance_transform_edt

from paint_shriek import curve


# Trace two of the original ink strokes as the burst expands, then follow
# just one fragment as it breaks apart. Coordinates are fractions of each tile.
WAKE_STRANDS = (
    ((.108, (.06,.42), ((.29,.34),(.37,.22),(.72,.27))),
     (.080, (.08,.66), ((.24,.86),(.52,1.00),(.78,.94)))),
    ((.080, (.04,.47), ((.26,.36),(.52,.25),(.88,.36))),
     (.098, (.08,.75), ((.29,.95),(.60,.69),(.88,.74)))),
    ((.083, (.035,.49), ((.23,.34),(.39,.46),(.88,.45))),
     (.075, (.13,.77), ((.30,.80),(.56,.81),(.87,.72)))),
    ((.078, (.04,.48), ((.29,.39),(.56,.52),(.85,.46))),
     (.070, (.07,.53), ((.33,.71),(.53,.42),(.81,.58)))),
    ((.077, (.50,.36), ((.65,.34),(.74,.29),(.89,.36))),
     (.064, (.10,.49), ((.27,.39),(.50,.53),(.66,.54)))),
    ((.142, (.18,.53), ((.28,.55),(.36,.55),(.49,.58))),),
    ((.165, (.45,.32), ((.47,.36),(.51,.40),(.55,.43))),),
)


def strand_matte(size, track, feather=0, blur=None, end_fade=0):
    width, height = size
    thick, start, *segments = track
    mask = Image.new('L', size)
    points = [(x*width, y*height) for x,y in curve(start, *segments)]
    ImageDraw.Draw(mask).line(points, fill=255, width=max(1, round(thick*height)), joint='curve')
    radius = max(.55, .013*height) if blur is None else blur
    matte = np.asarray(mask.filter(ImageFilter.GaussianBlur(radius)),
                       dtype=np.float32)[:, :, None]/255
    if feather:
        x = np.arange(width) / width
        margin = np.minimum(x-start[0], segments[-1][-1][0]-x)
        matte *= np.clip(margin/feather, 0, 1)[None,:,None]
    if end_fade:
        y, x = np.ogrid[:height, :width]
        for tip_x, tip_y in (points[0], points[-1]):
            distance = np.hypot(x-tip_x, y-tip_y)
            matte *= np.clip(distance/end_fade, 0, 1)[:, :, None]
    return matte


def shadow_body(pose, darkness, glint, far_eye, smear=0):
    image, ax, ay = pose
    pixels = np.array(image)
    rgb = pixels[:, :, :3].astype(np.float32)
    r, g, b = rgb.transpose(2, 0, 1)
    light = (.26*r + .63*g + .11*b) / 255
    opaque = pixels[:, :, 3] > 170
    shell = (r > 151) & (g > 128) & (r > b+2) & opaque
    eye_sockets = binary_fill_holes(shell) & (light < .24) & opaque
    # The farther socket opens through the edge of the mask on these drawings.
    # Paint that sliver separately because the closed-socket mask cannot find it.
    eye_x, eye_y, wide, high = far_eye
    sliver = Image.new('L', image.size)
    ImageDraw.Draw(sliver).ellipse((eye_x-wide, eye_y-high, eye_x+wide, eye_y+high), fill=200)
    edge_eye = np.asarray(sliver) * np.clip((.30-light)*7, 0, 1) * opaque
    depth = distance_transform_edt(opaque)
    rim = np.exp(-((depth-3)/2)**2) * light**2
    dark = np.array((5, 4, 11)) + light[:, :, None]*(30, 28, 43) + rim[:, :, None]*(5, 30, 18)
    # The root of the curl remains identifiable in the lit edge of the shadow.
    berries = (r > g+22) & (r > b+16)
    dark[berries] = .29*rgb[berries] + .71*dark[berries]
    pixels[:, :, :3] = np.rint(rgb*(1-darkness) + dark*darkness)
    result = Image.fromarray(pixels)
    eye_alpha = Image.fromarray(np.rint(np.maximum(eye_sockets*255, edge_eye)*glint).astype(np.uint8))
    glow = Image.new('RGBA', image.size, (138, 199, 173))
    haze = eye_alpha.filter(ImageFilter.GaussianBlur(5))
    if smear:
        streak = haze.point(lambda a: a//3)
        glow.putalpha(streak)
        for offset in (smear//3, smear*2//3, smear):
            result.alpha_composite(glow, (offset, 0))
    glow.putalpha(haze)
    result.alpha_composite(glow)
    glow = Image.new('RGBA', image.size, (205, 241, 220))
    glow.putalpha(eye_alpha.filter(ImageFilter.GaussianBlur(1.1)))
    result.alpha_composite(glow)
    return result, ax, ay


def ink_stream(pose, extent, beat, downward=False):
    image, ax, ay = pose
    pad = extent + 24
    canvas = Image.new('RGBA', (image.width+2*pad, image.height+2*pad))
    painter = ImageDraw.Draw(canvas)
    if downward:
        root = pad+image.width*.52, pad+image.height*.39
    else:
        root = pad+image.width*.68, pad+image.height*.64

    def map_path(points):
        rx, ry = root
        return [(rx+y, ry-x) if downward else (rx+x, ry+y) for x,y in points]

    for i, (side, reach, thick) in enumerate(((-30, .82, 12), (-7, 1, 16), (18, .90, 11), (33, .73, 7))):
        end = extent*reach
        tail = side + 13*sin(beat+i*.9)
        stroke = curve(
            (-26, side-6), ((.26*end, side-thick), (.62*end, tail+11), (end, tail)),
            ((.71*end, tail+16), (.41*end, side+thick), (-18, side+thick)),
        )
        painter.polygon(map_path(stroke), fill=('#100d1e','#090711','#356954','#181426')[i])
        if i == 2:
            vein = curve((4,side+3), ((.32*end,side-7),(.50*end,tail+9),(.88*end,tail+4)))
            painter.line(map_path(vein), fill='#79ac91', width=3)
    canvas = canvas.filter(ImageFilter.GaussianBlur(.65))
    canvas.alpha_composite(image, (pad,pad))
    l,t,r,b = canvas.getbbox()
    return canvas.crop((l,t,r,b)), ax+pad-l, ay+pad-t


def sharp_blade(length, thickness, bend):
    """The charm compresses the caster into a pointed silhouette at peak speed."""
    pad = 12
    canvas = Image.new('RGBA', (length+24, thickness+24))
    draw = ImageDraw.Draw(canvas)

    def shape(points):
        return [(pad+x*length, pad+y*thickness) for x,y in points]

    edge = curve(
        (.015,.61), ((.17,.31),(.38,.23),(.57,.22)),
        ((.65,.21),(.70,.13),(.76,.08)),
        ((.75,.19),(.70,.25),(.72,.27)),
        ((.83,.27),(.93,.19+bend),(1.0,.20+bend)),
        ((.94,.31),(.88,.35),(.78,.44)),
        ((.84,.42),(.94,.38),(.99,.45)),
        ((.92,.49),(.89,.59),(.83,.63)),
        ((.90,.65),(.98,.61),(.99,.70)),
        ((.87,.76),(.82,.81),(.67,.83)),
        ((.73,.83),(.76,.90),(.86,.89)),
        ((.53,.95),(.28,.77),(.015,.61)),
    )
    draw.polygon(shape(edge),fill='#0b0914')
    draw.line(shape(edge),fill='#262239',width=3,joint='curve')
    upper = curve((.10,.58), ((.27,.48),(.37,.37),(.53,.37)),
                  ((.66,.37),(.77,.33),(.91,.27+bend)))
    lower = curve((.21,.68), ((.37,.67),(.46,.76),(.58,.73)), ((.67,.69),(.73,.70),(.89,.63)))
    draw.line(shape(upper),fill='#648e7a',width=3)
    draw.line(shape(lower),fill='#2f5148',width=3)
    eye = curve((.14,.58), ((.22,.46),(.30,.42),(.42,.42)),
                ((.38,.48),(.27,.54),(.14,.58)))
    draw.polygon(shape(eye),fill='#d6f5e2')
    ax, ay = round(pad+.41*length), round(pad+thickness+27)
    return canvas.filter(ImageFilter.GaussianBlur(.65)), ax, ay


def ink_wake(original, beat):
    pixels = np.array(original)
    density = pixels[:, :, 3:4].astype(np.float32)/255
    ink = np.array((7, 6, 15)) + density*(12, 10, 18)
    if beat < len(WAKE_STRANDS):
        for track, shade in zip(WAKE_STRANDS[beat], ((106,165,133),(69,127,102))):
            matte = strand_matte(original.size, track)
            ink = ink*(1-matte) + shade*matte
    pixels[:, :, :3] = np.rint(ink)
    return Image.fromarray(pixels)


def sharp_impact(original):
    pixels = np.array(original)
    light = pixels[:, :, :3].max(axis=2).astype(np.float32)/255
    stops = (0, .23, .53, .83, 1)
    colors = ((8, 6, 16), (32, 34, 48), (76, 126, 108), (149, 199, 178), (230, 247, 234))
    for channel, values in enumerate(zip(*colors)):
        pixels[:, :, channel] = np.rint(np.interp(light, stops, values))
    return Image.fromarray(pixels)

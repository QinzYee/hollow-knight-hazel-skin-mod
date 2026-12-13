"""Draw void figures, mint glints and the caster's torn cloak for Abyss Shriek."""

from math import ceil, floor, hypot, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_fill_holes


INK = ('#07080d', '#171820')
INK_FOLD = ('#0e1017', '#252631')
JADE = ('#406d54', '#689b7a')
MOSS = ('#284d3a', '#487b5d')


def curve(start, *segments):
    points = [start]
    for a, b, end in segments:
        x, y = points[-1]
        for i in range(1, 17):
            t = i / 16
            u = 1 - t
            points.append((u**3*x + 3*u*u*t*a[0] + 3*u*t*t*b[0] + t**3*end[0],
                           u**3*y + 3*u*u*t*a[1] + 3*u*t*t*b[1] + t**3*end[1]))
    return points


def void_figure(lean, breath, glint):
    """A broad gel head tapers into a tail, with the crest pulled into flame."""
    image = Image.new('RGBA', (144, 228))
    ink = ImageDraw.Draw(image)
    sway = round(lean * 12)
    crest = curve(
        (69+sway, 16),
        ((87+sway, 34), (69+sway, 45), (87+sway, 52)),
        ((93+sway, 53), (103+sway, 32), (105+sway, 25)),
        ((111, 49), (133, 72), (131, 102)),
        ((134, 145), (96, 168), (73, 218)),
        ((69, 194), (55, 185), (51, 164)),
        ((45, 175), (42, 186), (31, 192)),
        ((41, 166), (18, 152), (13, 121)),
        ((3, 91), (24, 55), (42+sway, 44)),
        ((47+sway, 63), (60+sway, 51), (69+sway, 16)))
    ink.polygon(crest, fill='#0b0915')
    ink.line(crest, fill='#312946', width=4, joint='curve')
    raised_edge = curve((37+sway, 52), ((11, 82), (13, 113), (28, 136)),
                        ((34, 143), (39, 141), (43, 143)))
    ink.line(raised_edge, fill='#46526a', width=4)
    highlight = curve((40+sway, 64), ((25, 78), (23, 96), (25, 103)))
    ink.line(highlight, fill='#548f7c', width=3)
    reflected = curve((115, 120), ((111, 139), (105, 147), (91, 163)),
                      ((98, 153), (100, 135), (103, 124)))
    ink.polygon(reflected, fill='#26233c')

    throat_y = 136 + round(4*breath)
    mouth = curve(
        (72, 111), ((97, 109), (104, throat_y), (90, throat_y+18)),
        ((88, throat_y+26), (77, throat_y+34), (74, throat_y+47)),
        ((64, throat_y+27), (48, throat_y+19), (49, throat_y+4)),
        ((46, throat_y-9), (55, 113), (72, 111)))
    ink.polygon(mouth, fill='#080710', outline='#362e4d', width=3)
    ink.line(curve((53,throat_y+4), ((56,throat_y+21),(68,throat_y+28),(74,throat_y+37))),
             fill='#49425d', width=2)

    eyes = Image.new('RGBA', image.size)
    draw = ImageDraw.Draw(eyes)
    for x, direction in ((48+sway//3, 1), (96+sway//3, -1)):
        y = 84 + direction * round(3*lean)
        lid = curve((x-13, y), ((x-11,y-10), (x+8,y-13), (x+13,y-3)),
                    ((x+15,y+11), (x-8,y+13), (x-13,y)))
        draw.polygon(lid, fill=(164, 247, 204, round(255*glint)))
        draw.ellipse((x-8,y-5,x+8,y+6), fill=(223, 255, 234, round(255*glint)))
    image.alpha_composite(eyes.filter(ImageFilter.GaussianBlur(6)))
    image.alpha_composite(eyes)
    return image


# Center, left and right figures are keyed in the original wave's world units.
# Each tuple describes x, top, width, height, tilt and opacity.
WAVE = (
    ((-.02, -.42, .34, .89, -.10, .92),),
    ((-.01, .69, .72, 1.97, -.18, 1),),
    ((-.03, .88, .87, 2.17, -.15, 1), (-.63, .54, .64, 1.50, -.60, .86)),
    ((.01, 1.03, .92, 2.34, .12, 1), (-.76, .88, .71, 1.66, -.61, .95), (.71, .63, .66, 1.50, .65, .89)),
    ((.03, 1.06, .94, 2.34, .22, 1), (-.83, 1.01, .74, 1.66, -.66, .97), (.81, .92, .72, 1.65, .64, .97)),
    ((-.01, 1.13, .93, 2.29, -.14, 1), (-.88, 1.04, .71, 1.62, -.71, .96), (.89, 1.04, .74, 1.70, .75, .95)),
    ((.04, 1.16, .89, 2.25, .18, .95), (-.94, 1.13, .67, 1.59, -.81, .88), (.96, 1.10, .70, 1.64, .77, .90)),
    ((.04, 1.20, .81, 2.13, .26, .78), (-1.02, 1.18, .63, 1.48, -.94, .73), (1.04, 1.15, .65, 1.52, .94, .77)),
    ((.10, 1.23, .59, 1.82, .31, .39), (-1.03, 1.23, .53, 1.22, -.99, .44), (1.05, 1.22, .53, 1.28, .99, .47)),
    (),
    (),
    (),
    (),
)


def shriek_wave(original, info, index):
    pixels = np.array(original)
    rgb = pixels[:, :, :3].astype(np.float32)
    light = np.max(rgb, axis=2) / 255
    # Soft violet void underneath the painted forms and a cool rim on the
    # rising wisps. The original plume supplies the dissolving silhouette.
    stops = (0, .18, .43, .71, 1)
    colors = ((4, 2, 10), (11, 7, 24), (27, 21, 46), (50, 55, 78), (112, 165, 144))
    for channel, values in enumerate(zip(*colors)):
        pixels[:, :, channel] = np.rint(np.interp(light, stops, values))
    canvas = Image.fromarray(pixels)
    x0, y0, x1, y1 = info['worldBounds']
    px = original.width / (x1-x0)
    py = original.height / (y1-y0)
    shapes = WAVE[index]
    # The outer figures are behind the center one and break apart sooner.
    for x, top, wide, high, lean, strength in (*shapes[1:], *shapes[:1]):
        spirit = void_figure(lean, sin(index*1.3), min(1, strength*1.3))
        spirit = spirit.resize((max(1, round(wide*px)), max(1, round(high*py))),
                               Image.Resampling.LANCZOS)
        if strength < 1:
            spirit.putalpha(spirit.getchannel('A').point(lambda a: round(a*strength)))
        canvas.alpha_composite(spirit, (round((x-x0)*px-spirit.width/2), round((y1-top)*py)))
    return canvas


def shriek_base(original):
    pixels = np.array(original)
    light = np.max(pixels[:, :, :3], axis=2) / 255
    pixels[:, :, :3] = np.rint(np.array((14, 10, 24)) + light[:, :, None] * (23, 43, 38))
    return Image.fromarray(pixels)


def shade_caster(pose, strength, front=False):
    image, ax, ay = pose
    pixels = np.array(image)
    rgb = pixels[:, :, :3].astype(np.float32)
    light = (.24*rgb[:, :, 0] + .64*rgb[:, :, 1] + .12*rgb[:, :, 2]) / 255
    tinted = np.stack([low+span*light**1.35 for low, span in ((5, 41), (3, 33), (11, 57))], axis=2)
    if front:
        y, x = np.ogrid[:image.height, :image.width]
        spill = np.exp(-((x-ax+9)/62)**2 - ((y-ay+184)/35)**2) * light**2
        tinted += spill[:, :, None] * (8, 27, 22)
    warm = (rgb[:, :, 0] > rgb[:, :, 1]+22) & (rgb[:, :, 0] > rgb[:, :, 2]+18)
    # The fruit and its ribbon still locate the ponytail root in silhouette.
    tinted[warm] = .51*tinted[warm] + .49*rgb[warm]
    pixels[:, :, :3] = np.rint(tinted*strength + rgb*(1-strength))
    body = Image.fromarray(pixels)
    if front:
        eyes = Image.new('RGBA', body.size)
        draw = ImageDraw.Draw(eyes)
        for side in (-1, 1):
            x, y = ax+side*22, ay-166
            slit = curve((x-14,y-1), ((x-11,y-8),(x+7,y-9),(x+13,y-4)),
                         ((x+13,y+7),(x-10,y+9),(x-14,y-1)))
            draw.polygon(slit, fill=(166, 249, 207, 241))
            draw.ellipse((x-10, y-4, x+8, y+4), fill=(230, 255, 238, 255))
        body.alpha_composite(eyes.filter(ImageFilter.GaussianBlur(8)))
        body.alpha_composite(eyes)
    else:
        red, green, blue = rgb.transpose(2, 0, 1)
        mask = (red > 165) & (green > 143) & (red > blue+3) & (pixels[:, :, 3] > 185)
        open_eyes = binary_fill_holes(mask) & (light < .24) & (pixels[:, :, 3] > 185)
        eye_alpha = Image.fromarray(open_eyes.astype(np.uint8)*190)
        glint = Image.new('RGBA', body.size, (182, 242, 210))
        glint.putalpha(eye_alpha.filter(ImageFilter.GaussianBlur(3.4)))
        body.alpha_composite(glint)
        glint.putalpha(eye_alpha.filter(ImageFilter.GaussianBlur(.8)))
        body.alpha_composite(glint)
    return body, ax, ay


def cloak_ribbons(pose, ribbons):
    """Paint tapered cloth above the body pivot in the same sprite as the figure."""
    image, ax, ay = pose
    margin = ceil(max(width for width, _, _, _ in ribbons)) + 3
    xs, ys = zip(*(point for _, _, root, path in ribbons for point in (root, *path)))
    left, top = min(-ax, floor(min(xs))-margin), min(-ay, floor(min(ys))-margin)
    right = max(image.width-ax, ceil(max(xs))+margin)
    bottom = max(image.height-ay, ceil(max(ys))+margin)
    layer = Image.new('RGBA', (2*(right-left), 2*(bottom-top)))
    draw = ImageDraw.Draw(layer)

    for width, (fill, fold), root, path in ribbons:
        points = curve(root, path)
        samples = []
        last = len(points)-1
        for i, (x, y) in enumerate(points):
            a, b = points[max(0, i-1)], points[min(last, i+1)]
            dx, dy = b[0]-a[0], b[1]-a[1]
            norm = max(.01, hypot(dx, dy))
            t = i/last
            radius = width * (1-t)**.7 * (.80+.30*sin(pi*t))
            samples.append((x, y, -dy*radius/norm, dx*radius/norm))

        def rail(points, offset):
            return [(2*(x+nx*offset-left), 2*(y+ny*offset-top)) for x,y,nx,ny in points]

        draw.polygon(rail(samples, -1.05) + rail(reversed(samples), 1.00), fill='#07080c')
        colored = samples[2:]
        draw.polygon(rail(colored, -.92) + rail(reversed(colored), .84), fill=fill)
        fold_start = samples[4:]
        draw.polygon(rail(fold_start, -.48) + rail(reversed(fold_start), -.18), fill=fold)

    canvas = layer.resize((right-left, bottom-top), Image.Resampling.LANCZOS)
    canvas.alpha_composite(image, (-ax-left, -ay-top))
    x0, y0, x1, y1 = canvas.getbbox()
    return canvas.crop((x0,y0,x1,y1)), -left-x0, -top-y0


def void_cloak(pose, spread, phase):
    """Unfurl both halves of the collar on staggered arcs."""
    ribbons = []
    for side in (-1, 1):
        shades = (INK, JADE, INK_FOLD) if side < 0 else (MOSS, INK_FOLD, INK)
        for limb, (start_y, length, turn, width) in enumerate((
            (-88, 1.11, -38, 9), (-71, 1, -3, 13), (-54, .76, 26, 17),
        )):
            end = spread*length
            wave = 41*sin(phase+side*1.12+limb*.91)
            tip = start_y+turn+wave
            path = ((side*end*.38, start_y+17-wave*.28),
                    (side*end*.76, tip+38), (side*end, tip))
            ribbons.append((width, shades[limb], (side*19, start_y), path))
    return cloak_ribbons(pose, ribbons)

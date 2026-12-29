"""Bake Hazel's Shape of Unn poses and the focus speech bubble."""

from math import sin, pi

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps

from pack_art import match_ink
from pack_superdash import ART, rgba
from paint_shriek import curve


GROUND = 195
CENTER = 146


def lower_tail(body):
    width, height = body.size

    def drop(x):
        t = max(0, (x / width - .56) / .44)
        return 60 * t * t * (3 - 2 * t)

    mesh = []
    for left in range(0, width, 16):
        right = min(left + 16, width)
        dl, dr = drop(left), drop(right)
        mesh.append(((left, 0, right, height),
                     (left, -dl, left, height - dl, right, height - dr, right, -dr)))
    lowered = body.transform(body.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    return lowered.crop(lowered.getbbox())


def arch_belly(body, rise):
    if not rise:
        return body

    width, height = body.size
    peak = width * .71

    def offset(x):
        phase = x / (2 * peak) if x < peak else .5 + (x - peak) / (2 * (width - peak))
        return rise * (sin(pi * phase) ** 2 - 1)

    mesh = []
    for left in range(0, width, 5):
        right = min(left + 5, width)
        y1, y2 = offset(left), offset(right)
        mesh.append(((left, 0, right, height + rise),
                     (left, y1, left, height + rise + y1, right, height + rise + y2, right, y2)))
    return body.transform((width, height + rise), Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


def back_details(canvas, x, y, width, style):
    shell = style in ('_shell', '_both')
    spores = style in ('_spore', '_both')
    pen = ImageDraw.Draw(canvas)
    ink = '#211f28'
    if shell:
        left = x + round(width * .22)
        right = x + round(width * .93)
        pen.ellipse((left, y - 21, right, y + 33), fill='#3d5451', outline=ink, width=4)
        pen.arc((left + 7, y - 17, right - 7, y + 25), 190, 344, fill='#879b8c', width=3)
        for fraction in (.38, .64):
            seam = left + round((right - left) * fraction)
            pen.arc((seam - 17, y - 21, seam + 14, y + 33), 271, 84, fill='#263836', width=3)
    if spores:
        for portion, rise, radius in ((.33, 7, 10), (.58, 12, 13), (.76, 6, 8)):
            cx = x + round(width * portion)
            cy = y - rise - (12 if shell else 0)
            base = y - 10 if shell else y + 18
            if not shell:
                # Register to the actual back at this phase of the stride.
                while base < GROUND - 1 and canvas.getpixel((cx, base))[3] < 200:
                    base += 1
                base += 3
            pen.rounded_rectangle((cx - 4, cy + 3, cx + 5, base), 3, fill='#c4cbad', outline=ink, width=2)
            pen.ellipse((cx - radius, cy - radius // 2, cx + radius, cy + 6),
                        fill='#726b86', outline=ink, width=2)
            pen.ellipse((cx - 4, cy - 2, cx, cy + 1), fill='#c2d2aa')


def slug_pose(head, body, width, height, nod=0, pitch=0, front=False, glow=0, lift=0, style='', arch=0,
              stride=None):
    canvas = Image.new('RGBA', (294, 222))
    width = round(width * 1.15)
    height = round(height * 1.12)
    fill = arch_belly(body.resize((width, height), Image.Resampling.LANCZOS), arch)
    # Match the standing sprite's ink after resampling the body at game scale.
    belly, ink_x, ink_y = match_ink(fill, 0, 0)
    body_x = CENTER - width // 2 if front else CENTER - 26 + (124 - width) // 6
    if stride is not None:
        body_x += stride[1]
    belly_top = GROUND - belly.height - lift
    body_top = belly_top + ink_y
    canvas.alpha_composite(belly, (body_x - ink_x, belly_top))
    back_details(canvas, body_x, body_top, width, style)

    size = (124, 151) if front else (121, 151)
    head = head.resize(size, Image.Resampling.LANCZOS)
    if pitch:
        head = head.rotate(pitch, Image.Resampling.BICUBIC, expand=stride is not None)
    head_x = CENTER - size[0] // 2 if front else CENTER - 68 + (122 - width) // 5
    head_y = GROUND - size[1] - 4 + nod - lift
    if stride is not None:
        head_x += stride[0] - (head.width - size[0]) // 2
        head_y -= (head.height - size[1]) // 2
    canvas.alpha_composite(head, (head_x, head_y))

    if glow:
        # Three short mint accents follow the healing flash over the belly.
        # The game still draws the actual healing effect separately.
        light = Image.new('RGBA', canvas.size)
        pen = ImageDraw.Draw(light)
        color = (172, 238, 205, glow)
        for offset, depth, span in ((24, 41, 15), (50, 47, 12), (73, 49, 8)):
            x, y = body_x + offset, body_top + depth
            pen.arc((x, y, x + span, y + 10), 8, 164, fill=color, width=3)
        body_mask = Image.new('L', canvas.size)
        body_mask.paste(fill.getchannel('A'), (body_x, body_top))
        light.putalpha(ImageChops.multiply(light.getchannel('A'), body_mask))
        canvas.alpha_composite(light)

    left, top, right, bottom = canvas.getbbox()
    return canvas.crop((left, top, right, bottom)), CENTER - left, GROUND - top


def squash(pose, sx, sy):
    image, ax, ay = pose
    scaled = image.resize((round(image.width * sx), round(image.height * sy)), Image.Resampling.LANCZOS)
    return scaled, round(ax * sx), round(ay * sy)


def turn_around(pose):
    image, ax, ay = pose
    return ImageOps.mirror(image), image.width - ax, ay


def ink_hairline(head, front):
    # The soft fill left by the smaller hair tie reaches across the mask rim.
    # Sample clean mask paint beside it and reconnect the two ends of the ink.
    seam = [(92, 67), (97, 71), (102, 76), (103, 79), (101, 84),
            (99, 92), (98, 100), (98, 105)] if front else [
        (83, 67), (87, 71), (91, 76), (91, 80), (88, 85),
        (86, 92), (85, 99), (85, 105)
    ]
    x_points, y_points = zip(*seam)
    pixels = np.array(head)
    for y in range(y_points[0], y_points[-1]):
        x = round(np.interp(y, y_points, x_points))
        start = x - 10
        row = pixels[y, start:x + 1, :3]
        skin = pixels[y, start - 2:start + 1, :3].mean(axis=0)
        weight = np.clip(np.arange(len(row)) / 4, 0, 1)
        weight *= min(1, (y - y_points[0]) / 3, (y_points[-1] - y) / 4)
        row[:] = np.rint(row + (skin - row) * weight[:, None]).astype(np.uint8)
    paint = Image.new('RGBA', (head.width * 4, head.height * 4))
    ImageDraw.Draw(paint).line([(4 * x, 4 * y) for x, y in seam],
                               fill='#201c25', width=14, joint='curve')
    paint = paint.resize(head.size, Image.Resampling.LANCZOS)
    base = Image.fromarray(pixels)
    paint.putalpha(ImageChops.multiply(paint.getchannel('A'), base.getchannel('A')))
    base.alpha_composite(paint)
    return base


def resting_head(image, front=False):
    height = 190
    image = image.crop((0, 0, image.width, height))
    # Follow the mask rim and the outside of the braid so the old cloak does
    # not appear at the seam. Use the standing braid as the crawl hangs down.
    braid_edge = [(90, 190), (90, 167), (84, 148), (83, 139)] if front else [
        (94, 190), (86, 177), (86, 165), (89, 153), (81, 141)
    ]
    mask = Image.new('L', image.size)
    ImageDraw.Draw(mask).polygon(
        [(0, 0), (image.width, 0), (image.width, height), *braid_edge,
         (70, 146), (45, 146), (25, 142), (13, 136), (0, 119)], fill=255
    )
    head = ink_hairline(Image.composite(image, Image.new('RGBA', image.size), mask), front)
    # Shorten the hanging curl and guide its tip back along the body. Keep
    # the height of the head canvas so the face is sampled at the same scale.
    width = head.width
    pivot = width - 32
    start, tip = 126, 162

    def source(x, y):
        progress = (y - start) / (tip - start)
        ease = progress * progress * (3 - 2 * progress)
        # At the left edge of the braid, preserve the neighboring mask rim.
        hair = min(1, max(0, (x - 80) / 17))
        bend = ease * hair
        return pivot + (x - pivot - 9 * bend) / (1 - .20 * bend), y + (height - tip) * bend

    mesh = [((0, 0, width, start), (0, 0, 0, start, width, start, width, 0))]
    for top in range(start, tip, 4):
        bottom = min(top + 4, tip)
        for left in range(0, width, 6):
            right = min(left + 6, width)
            corners = ((left, top), (left, bottom), (right, bottom), (right, top))
            quad = tuple(value for corner in corners for value in source(*corner))
            mesh.append(((left, top, right, bottom), quad))

    curl = head.transform((width, tip), Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    tucked = Image.new('RGBA', (width, 169))
    tucked.paste(curl)
    tucked.paste(head.crop((0, 0, width, start)))
    return tucked


def unn_poses(poses, body_only=False):
    profile = Image.new("RGBA", (121, 169)) if body_only else resting_head(poses['idle'][0])
    front = Image.new("RGBA", (124, 169)) if body_only else resting_head(poses['front'][0], front=True)
    body = lower_tail(rgba(ART / 'grub-body.png'))

    yield 'unn_down1', *squash(poses['focus_bend'], 1.03, .91)
    yield 'unn_down2', *slug_pose(profile, body, 81, 81, nod=-17, pitch=-2)
    yield 'unn_down3', *slug_pose(profile, body, 96, 69, nod=-4, pitch=-1)
    yield 'unn_up1', *slug_pose(profile, body, 92, 72, nod=-6, pitch=-1)
    yield 'unn_up2', *slug_pose(profile, body, 79, 82, nod=-18, pitch=-2)
    yield 'unn_up3', *squash(poses['focus_bend'], 1.02, .94)

    for style in ('', '_shell', '_spore', '_both'):
        for i, (width, height, nod, pitch) in enumerate((
            (105, 59, 0, 0), (105, 61, -1, -.2), (107, 62, -2, -.4),
            (106, 60, -1, -.2), (105, 59, 0, 0),
        ), 1):
            yield f'unn_idle{i}{style}', *slug_pose(profile, body, width, height, nod, pitch, style=style)

        # Pull the tail in while the head lifts. The tail stays near its
        # contact point as the head reaches forward and the back flattens.
        for i, (width, height, nod, pitch, arch, head_dx, body_dx) in enumerate((
            (115, 55, 0, 3, 0, -3, 0),
            (108, 60, -3, 0, 9, -1, 0),
            (98, 64, -7, -4, 17, 2, 1),
            (86, 71, -12, -8, 25, 6, 2),
            (82, 72, -14, -9, 27, 7, 1),
            (88, 69, -11, -6, 22, 3, -4),
            (103, 62, -5, -1, 13, -4, -13),
            (118, 55, 2, 4, 4, -10, -21),
            (125, 53, 5, 7, 0, -12, -22),
            (122, 54, 3, 5, 0, -8, -12),
        ), 1):
            yield f'unn_walk{i}{style}', *slug_pose(profile, body, width, height, nod, pitch,
                                                    style=style, arch=arch, stride=(head_dx, body_dx))

        turn = slug_pose(profile, body, 98, 63, nod=-1, pitch=-.5, style=style)
        yield f'unn_turn1{style}', *turn_around(turn)
        yield f'unn_turn2{style}', *slug_pose(front, body, 84, 64, nod=-2, front=True, style=style)
        yield f'unn_turn3{style}', *turn

        for i, (width, height, nod, pitch, lift, glow) in enumerate((
            (100, 67, -4, 3, 12, 124), (105, 64, -1, 1, 5, 185), (109, 57, 2, 0, 0, 58),
        ), 1):
            yield f'unn_heal{i}{style}', *slug_pose(
                profile, body, width, height, nod, pitch, lift=lift, glow=glow, style=style
            )


def pack_unn_bubble(output):
    scale = 4
    size = (132, 66)
    tile = Image.new('RGBA', tuple(n * scale for n in size))

    def scaled(points):
        return [(round(x * scale), round(y * scale)) for x, y in points]

    # A single asymmetric silhouette includes the curved speech tail.
    contour = scaled(curve(
        (14, 39), ((3, 34), (3, 23), (13, 16)),
        ((22, 7), (37, 5), (53, 7)), ((73, 4), (86, 5), (101, 8)),
        ((116, 10), (126, 16), (127, 26)), ((132, 38), (118, 45), (105, 47)),
        ((86, 52), (70, 47), (57, 46)), ((48, 54), (37, 60), (27, 61)),
        ((32, 55), (33, 49), (34, 45)), ((26, 45), (18, 43), (14, 39)),
    ))
    mask = Image.new('L', tile.size)
    ImageDraw.Draw(mask).polygon(contour, fill=255)
    wash = Image.new('RGBA', tile.size)
    brush = ImageDraw.Draw(wash)
    pale, moss = (231, 230, 211), (177, 194, 179)
    for row in range(tile.height):
        shade = min(1, max(0, (row / scale - 13) / 42))
        color = tuple(round(a + (b - a) * shade) for a, b in zip(pale, moss))
        brush.line((0, row, tile.width, row), fill=color)
    wash.putalpha(mask)
    tile.alpha_composite(wash)
    draw = ImageDraw.Draw(tile)
    draw.line(contour, fill='#201f28', width=11, joint='curve')
    draw.line(scaled(curve((16, 22), ((21, 15), (36, 11), (49, 12)))),
              fill='#eeebd8', width=5)
    draw.line(scaled(curve((90, 43), ((99, 44), (114, 40), (120, 35)))),
              fill='#a2b5a5', width=5)

    def lettering(points, weight):
        points = scaled(points)
        for i, (x, y) in enumerate(points):
            pressure = .46 + .54 * sin(pi * i / (len(points) - 1)) ** .6
            radius = weight * scale * .5 * pressure
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill='#333c3d')

    # Give the two handwritten pairs different tilts and an uneven baseline.
    for dx, dy, tilt in ((0, 0, -.06), (49, 1, .09)):
        for strokes, weight in (
            (curve((21, 29), ((26, 31), (32, 26), (38, 28))), 3.8),
            (curve((49, 19), ((50, 25), (49, 32), (43, 38))), 3.9),
            (curve((50, 21), ((52, 20), (56, 18), (59, 20)),
                   ((60, 24), (55, 32), (58, 34)), ((60, 37), (65, 36), (66, 30))), 3.7),
        ):
            lettering([(x + dx + tilt * (y - 28), y + dy - tilt * (x - 42))
                       for x, y in strokes], weight)
    tile.resize(size, Image.Resampling.LANCZOS).save(output / 'HazelUnnBubble.png', optimize=True)

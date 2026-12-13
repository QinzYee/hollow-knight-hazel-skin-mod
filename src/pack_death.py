"""Project Hazel's death poses onto the original Knight sprite bounds."""

import json

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_fill_holes

from pack_art import ROOT


SOURCE = ROOT / 'art' / 'original-vfx' / 'death'


def load_poses(output):
    wanted = {'hurt', 'idle', 'fall'}
    poses = {}
    with Image.open(output / 'Hazel.png') as image:
        for line in (output / 'Hazel.tsv').read_text('ascii').splitlines():
            name, *coords = line.split('\t')
            if name not in wanted:
                continue
            x, y, w, h, _, _ = map(int, coords)
            poses[name] = image.crop((x, y, x + w, y + h))
    return poses


def mask_and_braid(figure, cracked):
    mask = Image.new('L', figure.size)
    ImageDraw.Draw(mask).polygon([
        (0, 0), (140, 0), (140, 159), (127, 172), (117, 186), (100, 191),
        (91, 181), (88, 168), (88, 151), (81, 144), (70, 149), (52, 151),
        (32, 150), (16, 144), (5, 137), (0, 133),
    ], fill=255)
    head = Image.composite(figure, Image.new('RGBA', figure.size), mask)
    if cracked:
        ImageDraw.Draw(head).line([(56, 61), (50, 83), (60, 93), (51, 105), (52, 112)],
                                  fill=(77, 60, 78, 255), width=3)
    return head.crop(head.getbbox())


def place(canvas, source, bounds, angle=0, opacity=1):
    if angle:
        source = source.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    left, top, right, bottom = bounds
    scale = min((right - left) / source.width, (bottom - top) / source.height)
    size = (max(1, round(scale * source.width)), max(1, round(scale * source.height)))
    fitted = source.resize(size, Image.Resampling.LANCZOS)
    if opacity != 1:
        fitted.putalpha(fitted.getchannel('A').point(lambda a: round(a * opacity)))
    canvas.alpha_composite(fitted, (round((left + right - fitted.width) / 2), bottom - fitted.height))


def normal_death(original, name, head, body):
    step = int(name[-4:])
    pixels = np.array(original)
    white = (pixels[..., :3].mean(axis=2) > 155) & (pixels[..., 3] > 119)
    rows = np.flatnonzero(np.any(white, axis=1))
    if len(rows):
        mask_bottom = int(rows[-1]) + 1
        pixels[..., 3][binary_dilation(binary_fill_holes(white), iterations=5)] = 0
    else:
        mask_bottom = round(original.height * .73)
    canvas = Image.fromarray(pixels)
    w, h = canvas.size
    if step <= 5:
        body_alpha = (1, 1, .99, .96, .91)[step - 1]
        place(canvas, body, (2, 2, w - 2, h - 3), angle=(7 - step * 2), opacity=body_alpha)
    else:
        place(canvas, head, (2, 0, w - 3, min(h - 1, mask_bottom + 7)), angle=4 - (step % 3) * 2)
    return canvas


def death_frames(output):
    poses = load_poses(output)
    head = mask_and_braid(poses['idle'], False)
    cracked = mask_and_braid(poses['idle'], True)
    rows = json.loads((SOURCE / 'manifest.json').read_text('utf-8'))
    frames = {}
    for row in rows:
        frames.update((frame['sprite'], frame) for frame in row['frames'])
    for name, frame in frames.items():
        with Image.open(SOURCE / frame['file']) as source:
            original = source.convert('RGBA')
        w, h = original.size
        canvas = Image.new('RGBA', original.size)
        if name.startswith('death_anim'):
            canvas = normal_death(original, name, head, poses['hurt'])
        elif name.startswith('head_'):
            place(canvas, cracked if name == 'head_cracked_option' else head, (1, 1, w - 1, h - 1))
        elif name.startswith('spike_death'):
            angles = (0, -12, -38, -71, -102, -129, -151, -171)
            place(canvas, poses['hurt'], (1, 1, w - 1, h - 1), angle=angles[int(name[-1])])
        elif name.startswith('acid_death'):
            angle = (0, 10, -8, 8, -6, 10)[int(name[-1])]
            place(canvas, poses['fall'], (2, 2, w - 2, h - 1), angle=angle)
        else:
            inset = round(w * .21) if name in ('v020015', 'v020016') else 2
            place(canvas, poses['hurt'], (inset, 4, w - inset, h - 3), opacity=.76 if inset > 2 else .94)
        yield 'Knight Death', frame, canvas

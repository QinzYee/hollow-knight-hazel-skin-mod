"""Render local-only still and animated previews without opening the game."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pack_v2 import ROOT


def compose(packed):
    with Image.open(packed / 'Hazel.png') as source:
        outfits = source.convert('RGBA')
    poses = {}
    for row in (packed / 'Hazel.tsv').read_text(encoding='ascii').splitlines():
        name, *points = row.split('\t')
        x, y, w, h, ax, ay = map(int, points)
        outfit = outfits.crop((x, y, x + w, y + h))
        sprite = Image.new('RGBA', (500, 430))
        sprite.alpha_composite(outfit, (210 - ax, 355 - ay))
        poses[name] = sprite
    return poses


def place(canvas, sprite, location, scale, y=0):
    mini = sprite.resize((round(sprite.width * scale), round(sprite.height * scale)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(mini, (round(location[0] - 210 * scale), round(location[1] - 355 * scale - y)))


def preview(poses, output):
    display = ImageFont.load_default(size=24)
    label = ImageFont.load_default(size=14)
    gallery = Image.new('RGBA', (1032, 930), '#1c212c')
    g = ImageDraw.Draw(gallery)
    g.text((24, 23), 'Hazel Knight 0.2', font=display, fill='#e6e6e8')
    g.text((1008, 33), 'OFFLINE SPRITE PREVIEW', font=label, fill='#a8b0c1', anchor='rt')
    for i, name in enumerate(('idle', 'front', 'up', 'down', 'run1', 'run3', 'rise', 'dash',
                              'slash', 'slash_down', 'sit', 'map')):
        x, y = 24 + (i % 4) * 248, 74 + (i // 4) * 278
        g.rounded_rectangle((x, y, x + 236, y + 263), radius=9, fill='#2e3543')
        place(gallery, poses[name], (x + 117, y + 217), 0.7)
        title = {'up': 'LOOK UP', 'down': 'LOOK DOWN', 'run1': 'STEP CONTACT', 'run3': 'STEP PASS',
                 'rise': 'JUMP'}.get(name, name.replace('_', ' ').upper())
        g.text((x + 118, y + 235), title, fill='#d6dbe4', font=label, anchor='mt')
    gallery.convert('RGB').save(output / 'Hazel-0.2-poses.png', optimize=True)

    moves = [
        ('IDLE', [('idle', 0)] * 3, [250, 250, 200]),
        ('LOOK DOWN', [('idle', 0), ('down', 0), ('idle', 0)], [220, 780, 210]),
        ('WALK', [(name, 0) for name in ('run1', 'run2', 'run3', 'run4', 'run2', 'run5', 'run5')] * 2,
         [100] * 14),
        ('RUN', list(zip(['run1', 'run2', 'run3', 'run3', 'run4', 'run2', 'run5', 'run5'] * 2,
                         [0, -2, 2, 4, 0, -2, 2, 4] * 2)), [83] * 16),
        ('JUMP', [('spring', 0), ('rise', 22), ('rise', 38), ('fall', 36), ('fall', 14), ('land', 0), ('idle', 0)],
         [100, 100, 100, 100, 100, 100, 250]),
        ('DASH', [('spring', 0), ('dash', 7), ('dash', 8), ('land', 0)], [90, 150, 160, 150]),
        ('SLASH', [('windup', 0), ('slash', 0), ('windup', 0), ('idle', 0)], [90, 160, 90, 180]),
        ('UP SLASH', [('windup', 0), ('slash_up', 0), ('idle', 0)], [80, 180, 200]),
        ('DOWN SLASH', [('rise', 30), ('slash_down', 41), ('fall', 32), ('land', 0)], [120, 160, 120, 150]),
        ('FOCUS', [('focus', 0)], [710]),
    ]
    frames, durations = [], []
    for title, sequence, times in moves:
        for (pose, y), duration in zip(sequence, times):
            plate = Image.new('RGBA', (660, 352), '#1c212c')
            d = ImageDraw.Draw(plate)
            d.rounded_rectangle((18, 18, 444, 332), radius=10, fill='#303846')
            d.rounded_rectangle((456, 18, 642, 332), radius=10, fill='#222a36')
            d.text((36, 36), title, fill='#e6e6e8', font=display)
            d.text((549, 41), 'GAME SCALE', font=label, fill='#a8b0c1', anchor='mt')
            d.line((46, 299, 414, 299), fill='#4c5667')
            d.line((497, 228, 602, 228), fill='#4c5667')
            place(plate, poses[pose], (224, 299), 0.83, y)
            place(plate, poses[pose], (548, 228), 0.245, y * 0.3)
            frames.append(plate.convert('RGB'))
            durations.append(duration)
    frames[0].save(output / 'Hazel-0.2-motion.gif', save_all=True, append_images=frames[1:],
                   duration=durations, loop=0, disposal=2, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packed', type=Path, default=ROOT / 'dist/HazelKnight-0.2.0/BepInEx/plugins/HazelKnight')
    parser.add_argument('--output', type=Path, default=ROOT / 'result_show')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    preview(compose(args.packed), args.output)


if __name__ == '__main__':
    main()

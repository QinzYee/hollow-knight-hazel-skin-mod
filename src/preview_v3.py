"""Render the packed 0.3 sprite art at large and approximate game scale."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pack_art import ROOT
from preview_v2 import compose, place


def pose_sheet(poses, output):
    gallery = Image.new('RGBA', (1032, 932), '#1c212c')
    g = ImageDraw.Draw(gallery)
    display = ImageFont.load_default(size=24)
    label = ImageFont.load_default(size=14)
    g.text((24, 23), 'Hazel Knight 0.3', font=display, fill='#e6e6e8')
    g.text((1008, 33), 'OFFLINE SPRITE PREVIEW', font=label, fill='#a8b0c1', anchor='rt')
    selected = [
        ('idle', 'IDLE'), ('walk2', 'WALK'), ('run_ready', 'RUN START'), ('run1', 'RUN'),
        ('windup', 'WIND-UP'), ('slash', 'SIDE STRIKE'), ('slash_follow', 'FOLLOW-THROUGH'), ('slash_return', 'RETURN'),
        ('slash_up', 'UP STRIKE'), ('up_follow', 'UP FOLLOW-THROUGH'), ('slash_down', 'DOWN STRIKE'),
        ('down_follow', 'DOWN FOLLOW-THROUGH'),
    ]
    for i, (name, title) in enumerate(selected):
        x, y = 24 + (i % 4) * 248, 74 + (i // 4) * 278
        g.rounded_rectangle((x, y, x + 236, y + 263), radius=9, fill='#303c4b')
        baseline = 205 if name == 'slash_down' else 219
        place(gallery, poses[name], (x + 117, y + baseline), 0.66)
        g.text((x + 118, y + 235), title, fill='#d6dbe4', font=label, anchor='mt')
    gallery.convert('RGB').save(output / 'Hazel-0.3-poses.png', optimize=True)


def motion(poses, output):
    # Timings match the sampled original walk, run and attack clips, except
    # that strike frames are held twice as long here to review the new poses.
    walk = ('walk1', 'walk2', 'walk2', 'walk3', 'walk4', 'walk4', 'walk1')
    run = ('run2', 'run3', 'run3', 'run4', 'run1', 'run4', 'run1')
    moves = [
        ('IDLE', ('idle',), (600,), 0, 0),
        ('LOOK DOWN', ('idle', 'down', 'idle'), (220, 620, 230), 0, 0),
        ('WALK', walk * 2, (100,) * 14, 0, 2.2),
        ('RUN', ('idle', 'run_ready', 'run_push', 'run1', 'run2', 'run1') + run * 2,
         (83,) * 20, 0, 3.7),
        ('STOP', ('run_brake', 'run_brake', 'run_settle', 'run_settle', 'idle'), (42, 42, 42, 42, 420), 0, 0),
        ('SIDE STRIKE  0.5x', ('windup', 'slash', 'slash_follow', 'slash_follow', 'slash_return', 'idle'),
         (100, 100, 100, 100, 100, 370), 0, 0),
        ('UP STRIKE  0.5x', ('up_ready', 'slash_up', 'up_follow', 'up_follow', 'up_return', 'idle'),
         (100, 100, 100, 100, 100, 370), 0, 0),
        ('DOWN STRIKE  0.5x', ('down_ready', 'slash_down', 'down_follow', 'down_follow', 'down_return', 'fall'),
         (100, 100, 100, 100, 100, 370), 41, 0),
    ]
    display = ImageFont.load_default(size=24)
    label = ImageFont.load_default(size=14)
    frames, durations = [], []
    for title, sequence, times, height, travel in moves:
        for i, (name, duration) in enumerate(zip(sequence, times)):
            plate = Image.new('RGBA', (700, 352), '#1c212c')
            d = ImageDraw.Draw(plate)
            d.rounded_rectangle((18, 18, 468, 333), radius=10, fill='#303846')
            d.rounded_rectangle((481, 18, 682, 333), radius=10, fill='#40676c')
            d.text((37, 35), title, fill='#e6e6e8', font=display)
            d.text((581, 41), 'GAME SCALE', font=label, fill='#e5edec', anchor='mt')
            d.line((47, 299, 439, 299), fill='#4c5667')
            d.line((500, 228, 664, 228), fill='#72979b')
            place(plate, poses[name], (242, 299), 0.82, height)
            game_x = 581 + (len(sequence) - 1) * travel / 2 - i * travel
            place(plate, poses[name], (game_x, 228), 0.229, height * 0.28)
            frames.append(plate.convert('RGB'))
            durations.append(duration)
    frames[0].save(output / 'Hazel-0.3-motion.gif', save_all=True, append_images=frames[1:],
                   duration=durations, loop=0, disposal=2, optimize=True)


def compare(poses, previous, output):
    earlier = compose(previous)
    canvas = Image.new('RGBA', (864, 376), '#1c212c')
    draw = ImageDraw.Draw(canvas)
    display = ImageFont.load_default(size=24)
    label = ImageFont.load_default(size=14)
    draw.text((22, 18), 'Outline at gameplay size', font=display, fill='#e6e6e8')
    for i, (title, sprite) in enumerate((('0.2', earlier['idle']), ('0.3', poses['idle']))):
        left = 22 + i * 417
        draw.rounded_rectangle((left, 63, left + 401, 349), radius=9, fill='#344251')
        draw.rounded_rectangle((left + 226, 103, left + 385, 333), radius=9, fill='#6a9798')
        draw.text((left + 15, 79), title, fill='#e5eaeb', font=label)
        height = sprite.getbbox()[3] - sprite.getbbox()[1]
        place(canvas, sprite, (left + 116, 315), 213 / height)
        place(canvas, sprite, (left + 302, 262), 67 / height)
    canvas.convert('RGB').save(output / 'Hazel-0.3-outline.png', optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packed', type=Path, default=ROOT / 'dist/HazelKnight-0.3.0/BepInEx/plugins/HazelKnight')
    parser.add_argument('--previous', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'result_show')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    poses = compose(args.packed)
    pose_sheet(poses, args.output)
    motion(poses, args.output)
    if args.previous:
        compare(poses, args.previous, args.output)


if __name__ == '__main__':
    main()

"""Review the shipped frames offline at enlarged and gameplay scales."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pack_art import ROOT
from preview_v2 import compose, place


def ink_comparison(previous, current, output):
    canvas = Image.new('RGBA', (940, 439), '#192431')
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.load_default(size=23)
    label = ImageFont.load_default(size=14)
    draw.text((23, 17), 'Outline across poses', fill='#e7eaf0', font=title)
    modes = [('idle', 'IDLE'), ('walk2', 'WALK'), ('run1', 'RUN'), ('slash', 'SLASH'),
             ('slash_up', 'UP'), ('slash_down', 'DOWN'), ('dash', 'DASH')]
    for column, (name, caption) in enumerate(modes):
        x = 120 + column * 114
        draw.text((x, 68), caption, fill='#d3dfea', font=label, anchor='mt')
        for row, poses in enumerate((previous, current)):
            top = 96 + row * 148
            draw.rounded_rectangle((x - 53, top, x + 53, top + 137), radius=7, fill='#557b9a')
            place(canvas, poses[name], (x + 2, top + 103), 0.305, 9 if name == 'slash_down' else 0)
    draw.text((17, 155), '0.3', fill='#d3dfea', font=label)
    draw.text((17, 303), '0.4', fill='#d3dfea', font=label)
    canvas.convert('RGB').save(output / 'Hazel-0.4-ink.png', optimize=True)


def motion(poses, output):
    # The idle holds mirror BreathEnds and BreathPeriod in PoseSelection.cs.
    # Regular slash uses one 50 ms frame for each active pose.
    idle = ('idle', 'breath_in1', 'breath_in2', 'breath_hold', 'breath_out1', 'breath_out2', 'idle')
    walk = ('walk1', 'walk2', 'walk2', 'walk3', 'walk4', 'walk4', 'walk1')
    run = ('run2', 'run3', 'run3', 'run4', 'run1', 'run4', 'run1')
    tracks = [
        ('IDLE BREATH', idle, (460, 140, 220, 410, 250, 200, 620), 0),
        ('WALK', walk, (100,) * 7, 0),
        ('RUN', ('run_ready', 'run_push', 'run1') + run + ('run_brake', 'run_settle', 'idle'),
         (83,) * 10 + (42, 42, 160), 0),
        ('SIDE SLASH  1x', ('idle', 'windup', 'slash', 'slash_follow', 'idle'), (200, 50, 50, 50, 530), 0),
        ('UP SLASH', ('up_ready', 'slash_up', 'up_follow', 'up_return', 'idle'), (50, 50, 100, 50, 330), 0),
        ('DOWN SLASH', ('down_ready', 'slash_down', 'down_follow', 'down_return', 'fall'), (50, 50, 100, 50, 300), 36),
        ('DASH', ('idle', 'dash_ready', 'dash', 'dash_stream', 'dash', 'dash_stream', 'dash_brake', 'run_settle', 'idle'),
         (260, 80, 80, 80, 80, 80, 40, 40, 440), 0),
    ]
    frames, durations = [], []
    display = ImageFont.load_default(size=24)
    label = ImageFont.load_default(size=14)
    for name, names, times, y in tracks:
        for i, (pose, duration) in enumerate(zip(names, times)):
            canvas = Image.new('RGBA', (710, 350), '#192431')
            draw = ImageDraw.Draw(canvas)
            draw.rounded_rectangle((17, 17, 474, 334), radius=10, fill='#303f55')
            draw.rounded_rectangle((486, 17, 693, 334), radius=10, fill='#557b9a')
            draw.text((35, 35), name, fill='#e7eaf0', font=display)
            draw.text((589, 39), 'GAME SCALE', fill='#f0f0f0', font=label, anchor='mt')
            draw.line((45, 304, 446, 304), fill='#536880')
            draw.line((508, 237, 669, 237), fill='#7d9caf')
            travel = 0 if name != 'DASH' else 47 - min(i, 6) * 15
            place(canvas, poses[pose], (245, 304), 0.84, y)
            place(canvas, poses[pose], (589 + travel, 237), 0.23, y * 0.28)
            frames.append(canvas.convert('RGB'))
            durations.append(duration)
    frames[0].save(output / 'Hazel-0.4-motion.gif', save_all=True, append_images=frames[1:],
                   duration=durations, loop=0, disposal=2, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packed', type=Path, default=ROOT / 'dist/HazelKnight-0.4.0/BepInEx/plugins/HazelKnight')
    parser.add_argument('--previous', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'result_show')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    poses = compose(args.packed)
    motion(poses, args.output)
    if args.previous:
        ink_comparison(compose(args.previous), poses, args.output)


if __name__ == '__main__':
    main()

"""Build the Super Dash sprite replacements and small trail decorations."""

import argparse
import json
from functools import lru_cache
from math import sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates

from pack_art import ROOT
from pack_death import death_frames
from paint_shadow_dash import ink_wake


ART = ROOT / 'art' / 'v0.5.12'
SOURCE = ROOT / 'art' / 'original-vfx' / 'superdash'
ATLAS_SIZE = (4096, 4096)
TRAIL_CELL = (256, 84)
TRAIL_FRAMES = 8
FRAME_CLIPS = {
    'SD Fx Charge', 'SD Fx Bling', 'SD Fx Burst', 'SD Break', 'SD Trail', 'SD Trail End',
    'SD Crys Grow', 'SD Crys Flash',
}
WHITE_WIND_CLIPS = {'SD Fx Burst', 'SD Break', 'SD Trail', 'SD Trail End'}

# Distance from the center, height, body width in tk2d units, and opacity.
# The two readable silhouettes follow the start of the wind and then gather
# inward before the native full-charge flash.
CHARGE_GATHER = (
    (1.25, -.29, .32, .82), (1.43, -.36, .35, .90), (1.51, -.43, .37, .97),
    (1.42, -.52, .38, 1), (1.31, -.60, .39, 1), (1.18, -.70, .39, 1),
    (1.04, -.78, .38, .98), (.93, -.84, .36, .94), (.78, -.87, .34, .89),
    (.64, -.91, .32, .79), (.53, -.95, .29, .60), (.40, -.97, .26, .38),
    (.31, -.99, .22, .17),
)


def rgba(path):
    with Image.open(path) as image:
        return image.convert('RGBA')


@lru_cache(maxsize=1)
def jellies():
    return tuple(rgba(ART / f'jelly-sprout-{i}.png') for i in (1, 2, 3))


def grub_poses(dash, spring):
    head, ax, ay = dash
    mask = Image.new('L', head.size)
    # Keep the mask, both cherries and the wind-swept spiral. Follow the ink
    # seam under the jaw and curl where they meet the old cape.
    ImageDraw.Draw(mask).polygon([
        (0, 0), (247, 0), (247, 85), (230, 86), (223, 91), (212, 92),
        (199, 88), (184, 85), (174, 87), (163, 93), (151, 98), (134, 104),
        (117, 107), (110, 105), (109, 110), (103, 118), (95, 126),
        (83, 139), (73, 146), (55, 152), (33, 155), (20, 155), (10, 150), (0, 145),
    ], fill=255)
    head = Image.composite(head, Image.new('RGBA', head.size), mask)
    body = rgba(ART / 'grub-body.png')
    for i, (name, width, height, x, y, angle) in enumerate((
        ('sd_grub1', 163, 70, 62, 104, -5),
        ('sd_grub2', 182, 66, 63, 105, -1),
        ('sd_grub3', 193, 63, 65, 107, 3),
        ('sd_grub4', 178, 68, 63, 105, 0),
        ('sd_grub_brake', 127, 81, 61, 98, 8),
    )):
        canvas = Image.new('RGBA', (278, 222))
        belly = body.resize((width, height), Image.Resampling.LANCZOS)
        belly = belly.rotate(angle, Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(belly, (x + 4, y + 5))
        animated = flutter_braid(head, i % 4).rotate((0, -.8, .3, .9, -.4)[i],
                                                     Image.Resampling.BICUBIC, expand=False)
        canvas.alpha_composite(animated, (4 + (0, -1, 0, 1, 0)[i], 5 + (0, -2, 0, 2, 1)[i]))
        left, top, right, bottom = canvas.getbbox()
        yield name, canvas.crop((left, top, right, bottom)), ax + 4 - left, ay + 5 - top

    image, ax, ay = spring
    for name, sx, sy in (
        ('sd_crouch1', 1.01, 0.98), ('sd_crouch2', 1.04, 0.93), ('sd_crouch3', 1.07, 0.88),
    ):
        bent = image.resize((round(image.width * sx), round(image.height * sy)), Image.Resampling.LANCZOS)
        yield name, bent, round(ax * sx), round(ay * sy)


def flutter_braid(head, index):
    pixels = np.asarray(head)
    y, x = np.mgrid[:head.height, :head.width].astype(np.float32)
    weight = np.clip((x - 110) / 115, 0, 1)
    weight *= weight
    wave = tau * index / 4 - weight * 1.35
    source = (y - 9.0 * weight * np.sin(wave), x - 1.6 * weight * np.cos(wave))
    shifted = np.stack([map_coordinates(pixels[..., c], source, order=1, mode='constant')
                        for c in range(4)], axis=-1)
    return Image.fromarray(shifted)


def green_flash(original):
    pixels = np.array(original)
    rgb = pixels[..., :3].astype(np.float32)
    power = np.clip((0.65 * rgb.max(axis=2) + 0.35 * rgb.mean(axis=2)) / 255, 0, 1)
    low = np.array([12, 23, 21])
    high = np.array([198, 233, 216])
    pixels[..., :3] = np.rint(low * power[..., None] + (high - low) * power[..., None] ** 1.3)
    return Image.fromarray(pixels)


def white_airflow(original):
    pixels = np.array(original)
    rgb = pixels[..., :3].astype(np.float32)
    grey = np.rint(.70 * rgb.max(axis=2) + .30 * rgb.mean(axis=2)).astype(np.uint8)
    pixels[..., :3] = grey[..., None]
    return Image.fromarray(pixels)


def opacity(image, factor):
    copy = image.copy()
    copy.putalpha(image.getchannel('A').point(lambda value: round(value * factor)))
    return copy


def charge_airflow(original, frame):
    canvas = white_airflow(original)
    index = int(frame['sprite'][-4:])
    if index >= len(CHARGE_GATHER):
        return canvas

    radius, y, width, strength = CHARGE_GATHER[index]
    left, _, _, top = frame['worldBounds']
    for side, source, reach, height, roll in (
        (-1, jellies()[0], 1.03, .035, 9),
        (1, jellies()[2], .93, -.06, -12),
    ):
        w = round(64 * width)
        h = round(w * source.height / source.width)
        jelly = source.resize((w, h), Image.Resampling.LANCZOS)
        jelly = jelly.rotate(roll, Image.Resampling.BICUBIC, expand=True)
        px = round(64*(side*radius*reach-left) - jelly.width/2)
        py = round(64*(top-y-height) - jelly.height/2)
        halo = Image.new('RGBA', (jelly.width+8, jelly.height+8), (171, 215, 193, 0))
        alpha = halo.getchannel('A')
        alpha.paste(jelly.getchannel('A'), (4, 4))
        halo.putalpha(alpha.filter(ImageFilter.GaussianBlur(1.65)))
        canvas.alpha_composite(opacity(halo, .49*strength), (px-4, py-4))
        canvas.alpha_composite(opacity(jelly, strength), (px, py))
    return canvas


def jelly_growth(size, sprite):
    width, height = size
    stage = int(sprite[-1])
    canvas = Image.new('RGBA', size)
    low, tall, bent = jellies()
    if stage == 0:
        sprouts = ((low, .97, .01, 0),)
    elif stage == 1:
        sprouts = ((tall, .93, .04, 0),)
    elif stage in (2, 3):
        sprouts = ((bent, .53, .46, 1), (low, .90, 0, 0))
    else:
        sprouts = ((tall, .58, .21, 0), (low, .57, .03, 0), (bent, .48, .52, 2))
    strength = (1, 1, 1, .9, 1, .98, .88, .8)[stage]
    for source, fraction, start, lift in sprouts:
        # Fit to the crystal's width and keep each drawing's aspect ratio.
        jelly_width = max(1, min(round(width * fraction), round((height-lift) * source.width / source.height)))
        jelly_height = max(1, round(jelly_width * source.height / source.width))
        jelly = source.resize((jelly_width, jelly_height), Image.Resampling.LANCZOS)
        left = (width-jelly_width)//2 if stage == 0 else min(width-jelly_width, round(width*start))
        canvas.alpha_composite(opacity(jelly, strength), (left, height-jelly_height-lift))
    return canvas


def frame_index():
    rows = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    return {row['clip']: row for row in rows}


def painted_frames():
    for clip, row in frame_index().items():
        if clip not in FRAME_CLIPS:
            continue
        for frame in row['frames']:
            original = rgba(SOURCE / frame['file'])
            if clip.startswith('SD Crys '):
                image = jelly_growth(original.size, frame['sprite'])
            elif clip == 'SD Fx Charge':
                image = charge_airflow(original, frame)
            elif clip in WHITE_WIND_CLIPS:
                image = white_airflow(original)
            else:
                image = green_flash(original)
            yield clip, frame, image
    root = SOURCE.parent
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    dash = next(group for group in manifest['groups'] if group['id'] == 'dash')
    wake = next(clip for row in dash['rows'] for clip in row['clips']
                if clip is not None and clip['name'] == 'Shadow Dash Burst')
    for beat, frame in enumerate(wake['frames']):
        yield wake['name'], frame, ink_wake(rgba(root / frame['file']), beat)


def into_atlas(image, order):
    rotations = {
        (0,1,2,3): None, (1,0,3,2): Image.Transpose.FLIP_LEFT_RIGHT,
        (2,3,0,1): Image.Transpose.FLIP_TOP_BOTTOM, (3,2,1,0): Image.Transpose.ROTATE_180,
        (1,3,0,2): Image.Transpose.ROTATE_270, (2,0,3,1): Image.Transpose.ROTATE_90,
        (0,2,1,3): Image.Transpose.TRANSPOSE, (3,1,2,0): Image.Transpose.TRANSVERSE,
    }
    op = rotations[tuple(order)]
    return image if op is None else image.transpose(op)


def shard_tiles():
    # The original emitter uses three rows in this order.
    atlas = Image.new('RGBA', (85, 243))
    for i, jelly in enumerate(jellies()):
        width = (38, 37, 44)[i]
        thumb = jelly.resize((width, round(width*jelly.height/jelly.width)), Image.Resampling.LANCZOS)
        thumb = thumb.rotate((19, -23, 32)[i], Image.Resampling.BICUBIC, expand=True)
        atlas.alpha_composite(thumb, ((85-thumb.width)//2, i*81+(81-thumb.height)//2))
    return atlas


def trail_tile(index):
    width, height = TRAIL_CELL
    phase = index / TRAIL_FRAMES
    image = Image.new('RGBA', TRAIL_CELL)
    brush = ImageDraw.Draw(image)
    rng = Random(7381)
    for _ in range(15):
        t = (phase + rng.random()) % 1
        x = round(10 + t * (width - 28))
        y = round(height / 2 + rng.uniform(-25, 25) * (0.72 + 0.46*t))
        a = round((sin(t*tau/2)**2) * rng.randint(53, 160))
        size = rng.randint(2, 5)
        brush.polygon(((x, y), (x+size, y-1), (x+size+2, y), (x+1, y+1)),
                      fill=(222, 222, 222, a))
    for i, (offset, y, width) in enumerate(((0.21, 22, 6), (0.66, 55, 7), (0.02, 41, 5))):
        t = (phase + offset) % 1
        fade = max(0, sin(t*tau/2)**2 - .35) / .65
        if fade < .12:
            continue
        thumb = white_airflow(jellies()[i])
        thumb = thumb.resize((width, max(3, round(width*thumb.height/thumb.width))), Image.Resampling.LANCZOS)
        image.alpha_composite(opacity(thumb, fade*.89), (round(18 + t*211), y))
    return image


def pack(output):
    atlas = Image.new('RGBA', ATLAS_SIZE)
    occupied = Image.new('1', ATLAS_SIZE)
    known = set()
    for _, frame, image in (*painted_frames(), *death_frames(output)):
        if frame['texturePathID'] != 376:
            raise ValueError('Unexpected Knight effects source atlas.')
        if image.getchannel('A').getbbox() is None:
            continue
        rect = tuple(frame['atlasRect'])
        if rect in known:
            continue
        known.add(rect)
        tile = into_atlas(image, frame['uvCornerOrder'])
        left, top, right, bottom = rect
        if tile.size != (right-left, bottom-top) or occupied.crop(rect).getbbox():
            raise ValueError('Inconsistent Super Dash UV tile: ' + frame['sprite'])
        atlas.paste(tile, (left,top))
        occupied.paste(1, rect)
    output.mkdir(parents=True, exist_ok=True)
    atlas.save(output / 'HazelKnightEffects.png', optimize=True)
    shard_tiles().save(output / 'GreenJellySuperDashShards.png', optimize=True)
    trail = Image.new('RGBA', (TRAIL_CELL[0] * TRAIL_FRAMES, TRAIL_CELL[1]))
    for i in range(TRAIL_FRAMES):
        trail.paste(trail_tile(i), (i*TRAIL_CELL[0], 0))
    trail.save(output / 'GreenJellySuperDashTrail.png', optimize=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    pack(parser.parse_args().output)

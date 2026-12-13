"""Bake fixed-foot breathing and matched ink into the Hazel sprite atlas."""

import argparse
from pathlib import Path

from PIL import Image

from pack_art import ROOT, edge_ink_width, match_ink, write_atlas
from pack_v2 import read_sheet
from pack_v3 import source_poses


ART = ROOT / 'art' / 'v0.4'
BREATH_KEYS = [
    # Name, mask lift, shoulder lift, cape expansion, and delayed curl sway.
    ('breath_in1', 0.8, 2.4, 1.0, -0.5),
    ('breath_in2', 2.4, 4.0, 1.8, 0.1),
    ('breath_hold', 3.5, 4.8, 2.1, 1.2),
    ('breath_out1', 2.7, 2.2, 1.5, 2.0),
    ('breath_out2', 0.8, 0.9, 0.5, 0.8),
]
DASH = [[('dash_ready', 329), ('dash', 1008)], [('dash_stream', 391), ('dash_brake', 1001)]]
# Match the mask mass of the neutral drawing. These are small corrections to
# frame art scale, measured from the character, excluding its blade and braid.
SCALE = {
    'focus': 0.965, 'prone': 0.965,
    'slash': 0.95, 'slash_follow': 0.955, 'slash_return': 0.975,
    'slash_up': 0.965, 'up_follow': 0.945,
    'down_ready': 0.945, 'slash_down': 0.94, 'down_follow': 0.94, 'down_return': 0.94,
    'dash_ready': 0.93, 'dash': 0.90, 'dash_stream': 0.90, 'dash_brake': 0.925,
}


def smooth(value):
    value = max(0, min(1, value))
    return value * value * (3 - 2 * value)


def breathe(sprite, ax, ay, head, chest, cape, curl):
    # Move the mask, collar and loose cloth on separately weighted parts of
    # the same drawing. Everything near the sole is exactly unmoved.
    pad = 8
    canvas = Image.new('RGBA', (sprite.width + pad * 2, sprite.height + pad * 2))
    canvas.paste(sprite, (pad, pad))
    ax += pad
    ay += pad
    collar = ay - 120
    shoe_top = ay - 36

    def source_point(x, y):
        mask = smooth((collar + 12 - y) / 30)
        body = smooth((shoe_top - y) / (shoe_top - collar))
        curl_zone = smooth((x - ax - 25) / 21) * (1 - mask) * body
        side = max(-1, min(1, (x - ax) / 50))
        dx = cape * side * (1 - mask) * body + curl * curl_zone
        lift = head * mask + chest * (1 - mask) * body
        return x - dx, y + lift

    mesh = []
    for y in range(0, canvas.height, 12):
        bottom = min(y + 12, canvas.height)
        for x in range(0, canvas.width, 12):
            right = min(x + 12, canvas.width)
            corners = ((x, y), (x, bottom), (right, bottom), (right, y))
            quad = tuple(coord for c in corners for coord in source_point(*c))
            mesh.append(((x, y, right, bottom), quad))
    warped = canvas.transform(canvas.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    fixed = canvas.crop((0, shoe_top, canvas.width, canvas.height))
    warped.paste(fixed, (0, shoe_top))
    bounds = warped.getbbox()
    return warped.crop(bounds), ax - bounds[0], ay - bounds[1]


def draw_poses(stowed_nail=True, nail=None):
    poses = [pose for pose in source_poses(nail_ink=3.6, stowed_nail=stowed_nail, nail=nail) if pose[0] != 'dash']
    poses.extend(read_sheet(ART / 'Hazel-dash.png', DASH, [[0, 650, 1312]] * 2,
                            [0, 630, 1199], 0.52, None, {}))

    return poses


def finish_poses(poses):
    idle = next(pose[1:] for pose in poses if pose[0] == 'idle')
    measured_idle = edge_ink_width(idle[0])
    inked = [(name, *finish_pose(name, sprite, ax, ay)) for name, sprite, ax, ay in poses]
    for name, *key in BREATH_KEYS:
        beat = breathe(*idle, *key)
        inked.append((name, *match_ink(*beat, reference_width=measured_idle)))
    return inked


def finish_pose(name, sprite, ax, ay):
    if name in SCALE:
        scale = SCALE[name]
        sprite = sprite.resize((round(sprite.width * scale), round(sprite.height * scale)), Image.Resampling.LANCZOS)
        ax, ay = round(ax * scale), round(ay * scale)
    return match_ink(sprite, ax, ay)


def pack(output):
    write_atlas(output, finish_poses(draw_poses()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    pack(parser.parse_args().output)

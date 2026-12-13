"""Crop, anchor and pack the unified Hazel sprite artwork."""

import argparse
import math
from pathlib import Path

from PIL import Image

from pack_art import ROOT, extract_sprite, outline_layer, write_atlas


ART = ROOT / 'art' / 'v0.2'
# Origins follow the torso rather than the changing silhouette of the hair or
# the blade. Feet set the vertical origin except in the downward strike.
MAIN = [
    [('idle', 162), ('front', 424), ('up', 693), ('down', 962), ('sit', 1235)],
    [('run1', 157), ('run2', 422), ('run3', 694), ('run4', 966), ('run5', 1232)],
    [('spring', 155), ('rise', 430), ('fall', 694), ('land', 958), ('dash', 1235)],
    [('windup', 333), ('slash', 568), ('slash_up', 787), ('slash_down', 1027), ('focus', 1244)],
]
EXTRA = [
    [('back', 182), ('back_walk', 532), ('map', 887), ('sit_map', 1250)],
    [('wall', 178), ('hurt', 517), ('prone', 919), ('recover', 1251)],
    [('swim', 172), ('raise', 537), ('lantern', 895), ('kneel', 1247)],
]
MAIN_GRIPS = {
    'windup': ((388, 962), (474, 897)), 'slash': ((499, 983), (392, 984)),
    'slash_up': ((721, 946), (705, 835)), 'slash_down': ((967, 1015), (920, 1107)),
}
EXTRA_GRIPS = {'raise': ((454, 884), (433, 754)), 'kneel': ((1237, 985), (1241, 1081))}


def load_nail():
    with Image.open(ART / '骨钉设定.png') as source:
        nail, x, y = extract_sprite(source.convert('RGBA'), (0, 0, *source.size))
    # Both points are taken from the provided artwork. They define the nail's
    # orientation and let a pose align the rectangular grip with the hand.
    return nail, complex(650 - x, 225 - y), complex(1585 - x, 607 - y)


def equip_nail(sprite, origin, source, grip, tip, foreground=False, nail_ink=0):
    nail, nail_grip, nail_tip = source
    hand = complex(*grip)
    direction = (complex(*tip) - hand) / (nail_tip - nail_grip)
    corners = [hand + direction * (point - nail_grip) for point in
               (0j, complex(nail.width), complex(0, nail.height), complex(nail.width, nail.height))]
    margin = math.ceil(nail_ink) + 2
    left = min(origin[0], math.floor(min(p.real for p in corners)) - margin)
    top = min(origin[1], math.floor(min(p.imag for p in corners)) - margin)
    right = max(origin[0] + sprite.width, math.ceil(max(p.real for p in corners)) + margin)
    bottom = max(origin[1] + sprite.height, math.ceil(max(p.imag for p in corners)) + margin)
    inverse = 1 / direction
    translation = nail_grip + (complex(left, top) - hand) * inverse
    armed = nail.transform((right - left, bottom - top), Image.Transform.AFFINE,
                           (inverse.real, -inverse.imag, translation.real,
                            inverse.imag, inverse.real, translation.imag), Image.Resampling.BICUBIC)
    if nail_ink:
        armed = outline_layer(armed, nail_ink)
    offset = origin[0] - left, origin[1] - top
    if foreground:
        figure = Image.new('RGBA', armed.size)
        figure.alpha_composite(sprite, offset)
        figure.alpha_composite(armed)
        # Hands stay above the handle when the nail crosses the skirt.
        cx, cy = grip[0] - origin[0], grip[1] - origin[1]
        hand_layer = sprite.crop((cx - 17, cy - 15, cx + 17, cy + 15))
        figure.paste(hand_layer, (grip[0] - left - 17, grip[1] - top - 15))
        armed = figure
    else:
        armed.alpha_composite(sprite, offset)
    bounds = armed.getbbox()
    return armed.crop(bounds), left + bounds[0], top + bounds[1]


def read_sheet(source, layout, grid, rows, scale, nail, grips, nail_ink=0):
    with Image.open(source) as image:
        sheet = image.convert('RGBA')
    for row, entries in enumerate(layout):
        for col, (pose, origin) in enumerate(entries):
            columns = grid[row]
            block = (columns[col], rows[row], columns[col + 1], rows[row + 1])
            sprite, left, top = extract_sprite(sheet, block)
            foot = top + sprite.height
            if pose in grips:
                hand, tip = grips[pose]
                sprite, left, top = equip_nail(sprite, (left, top), nail, hand, tip,
                                              foreground=pose == 'kneel', nail_ink=nail_ink)
            ax, ay = origin - left, foot - top
            if scale != 1:
                size = round(sprite.width * scale), round(sprite.height * scale)
                sprite = sprite.resize(size, Image.Resampling.LANCZOS)
            yield pose, sprite, round(ax * scale), round(ay * scale)


def base_poses(nail_ink=0, nail=None):
    if nail is None:
        nail = load_nail()
    regular = [0, 280, 555, 833, 1108, 1402]
    poses = list(read_sheet(ART / 'Hazel-poses.png', MAIN,
                           [regular, regular, regular, [245, 451, 682, 887, 1131, 1402]],
                           [0, 279, 544, 818, 1122], 1, nail, MAIN_GRIPS, nail_ink))
    poses.extend(read_sheet(ART / 'Hazel-extra-poses.png', EXTRA, [[0, 365, 715, 1100, 1448]] * 3,
                            [0, 360, 712, 1086], 0.765, nail, EXTRA_GRIPS, nail_ink))
    return poses


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    write_atlas(parser.parse_args().output, base_poses())

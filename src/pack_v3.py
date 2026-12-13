"""Build the enhanced Hazel atlas from the approved silhouette and action art."""

import argparse
from pathlib import Path

from pack_art import ROOT, ink_sprite, write_atlas
from pack_v2 import base_poses, equip_nail, load_nail, read_sheet


ART = ROOT / 'art' / 'v0.3'
LOCOMOTION = [
    [('walk1', 156), ('walk2', 446), ('walk3', 734), ('walk4', 1017)],
    [('run1', 158), ('run2', 443), ('run3', 724), ('run4', 1008)],
    [('run_ready', 147), ('run_push', 441), ('run_brake', 728), ('run_settle', 1016)],
]
COMBAT = [
    [('windup', 212), ('slash', 563), ('slash_follow', 888), ('slash_return', 1224)],
    [('up_ready', 216), ('slash_up', 555), ('up_follow', 880), ('up_return', 1220)],
    [('down_ready', 229), ('slash_down', 558), ('down_follow', 890), ('down_return', 1240)],
]
COMBAT_COLUMNS = [0, 373, 725, 1097, 1448]
COMBAT_ROWS = [0, 365, 722, 1086]
COMBAT_SCALE = 0.765
COMBAT_GRIPS = {
    'windup': ((295, 263), (390, 225)), 'slash': ((448, 222), (335, 200)),
    'slash_follow': ((994, 221), (1129, 250)), 'slash_return': ((1287, 264), (1391, 300)),
    'up_ready': ((321, 654), (418, 714)), 'slash_up': ((451, 487), (430, 348)),
    'up_follow': ((968, 632), (1075, 715)), 'up_return': ((1292, 621), (1390, 687)),
    'down_ready': ((175, 995), (110, 1071)), 'slash_down': ((475, 1003), (420, 1127)),
    'down_follow': ((967, 887), (1063, 788)), 'down_return': ((1320, 960), (1419, 908)),
}


def stow_nail(sprite, ax, ay, nail):
    # Keep the handle just behind the shoulder and layer the point beneath
    # the cape, as on the Knight's idle and locomotion poses.
    grip = ax + 57, ay - 111
    tip = ax + 8, ay - 26
    sprite, left, top = equip_nail(sprite, (0, 0), nail, grip, tip)
    return sprite, ax - left, ay - top


def source_poses(nail_ink=0, stowed_nail=True, nail=None):
    if nail is None:
        nail = load_nail()
    newer = {name for sheet in (LOCOMOTION, COMBAT) for row in sheet for name, _ in row}
    poses = [pose for pose in base_poses(nail_ink, nail) if pose[0] not in newer and pose[0] != 'run5']
    poses.extend(read_sheet(ART / 'Hazel-locomotion.png', LOCOMOTION, [[0, 296, 582, 871, 1184]] * 3,
                            [0, 452, 872, 1328], 0.65, nail, {}))
    poses.extend(read_sheet(ART / 'Hazel-combat.png', COMBAT, [COMBAT_COLUMNS] * 3,
                            COMBAT_ROWS, COMBAT_SCALE, nail, COMBAT_GRIPS, nail_ink))

    locomotion_names = {name for row in LOCOMOTION for name, _ in row}
    stowed = locomotion_names | {'idle', 'front', 'up', 'down'}
    for name, sprite, ax, ay in poses:
        if stowed_nail and name in stowed:
            sprite, ax, ay = stow_nail(sprite, ax, ay, nail)
        yield name, sprite, ax, ay


def pack(output):
    write_atlas(output, [(name, *ink_sprite(sprite, ax, ay)) for name, sprite, ax, ay in source_poses()])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    pack(parser.parse_args().output)

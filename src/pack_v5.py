"""Bake swimming, wall movement and a stowed nail into Hazel's existing artwork."""

import argparse
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import binary_fill_holes, distance_transform_edt

from paint_motion import motion_poses, accessory_follow
from pack_art import ROOT, edge_ink_width, extract_sprite, match_ink, write_atlas
from paint_costume import paint_stowed_nail, retie_cherries
from paint_dream_nail import clear_rear_mitten, draw_dream_nail
from paint_lantern import LANTERN_STRIDE, lantern_in_hand
from paint_shadow_dash import ink_stream, shadow_body, sharp_blade
from paint_shriek import INK, INK_FOLD, JADE, MOSS, cloak_ribbons, curve, shade_caster, void_cloak
from pack_superdash import grub_poses
from pack_unn import pack_unn_bubble, unn_poses
from pack_v2 import equip_nail
from pack_v3 import ART as COMBAT_ART, COMBAT, COMBAT_COLUMNS, COMBAT_GRIPS, COMBAT_ROWS, COMBAT_SCALE
from pack_v4 import BREATH_KEYS, breathe, draw_poses, finish_pose, finish_poses, smooth


# The shoulder seam is registered to each source drawing's foot anchor.
SIDE_CARRY = {
    'idle': (29, -104), 'front': (33, -104), 'up': (32, -103), 'down': (33, -97),
    'walk1': (29, -104), 'walk2': (27, -104), 'walk3': (28, -105), 'walk4': (28, -105),
    'run1': (34, -87), 'run2': (34, -85), 'run3': (34, -88), 'run4': (33, -86),
    'run_ready': (32, -89), 'run_push': (31, -87), 'run_brake': (33, -95),
    'run_settle': (29, -99),
    'spring': (33, -92), 'rise': (34, -91), 'fall': (35, -96), 'land': (31, -91),
}

BACK_CARRY = {
    'back': (-34, -104),
    'back_walk': (-36, -104),
}

GROUND_STRIKES = {
    'windup', 'slash', 'slash_follow', 'slash_return',
}
# The end pose leads into a second, slightly unwound beat with the blade visible.
DOWN_STRIKES = {
    'down_ready': None,
    'slash_down': (-2, 2, 0, (78, -65, -55)),
    'down_follow_nail': (12, 8, 0, (73, -67, -48)),
    'down_follow': (12, 8, 0, None),
    'down_release': (7, 4, 1, None),
    'down_return': None,
}
DOWN_ART = ROOT / 'art' / 'v0.5.3' / 'Hazel-down-thrust.png'
DOWN_NAIL_LENGTH = 123

# Facing left: head pitch, horizontal offset, lift, hem lift, spread,
# front knee lift, back knee lift, foot trail and separation (source pixels).
JUMP_POSES = {
    'jump_push':    (-21, -26, -11, -10, -6,  7, -2,  18,  3),
    'jump_collect': (-14, -19,  -6,  -4,  0, 12,  0,  15,  6),
    'jump_tuck':    ( -7, -11,   0,   5,  6, 18,  1,  10,  9),
    'jump_lift':    (  0,  -5,   4,  13, 11, 24,  4,   6, 11),
    'jump_float':   (  3,  -3,   7,  21, 14, 27,  8,   3, 12),
    'jump_apex':    (  2,  -4,   8,  28, 18, 26, 11,   1, 12),
    'fall_tip':     ( -2,  -7,   6,  31, 19, 24, 10,   0, 11),
    'fall_release': ( -8, -11,   2,  36, 21, 17,  7,  -4, 10),
    'fall_sweep':   (-14, -16,  -4,  43, 22,  8,  5,  -8,  8),
    'air_fall':     (-16, -17,  -7,  48, 20, -3,  6, -13,  6),
    'fall_flutter': (-14, -15,  -6,  39, 23, -2,  6, -12,  6),
    'fall_flare':   (-17, -17,  -7,  51, 18, -3,  7, -13,  6),
}

WING_JUMP_POSES = {
    'wing_gather':  (-22, -22, -19,  49, 19, 29, 12,  14, 12),
    'wing_tuck':    (-12, -14,  -7,  26, 22, 31, 17,  10, 14),
    'wing_kick':    ( 18,  -4,  14, -12, -8,  2, -5,   1,  6),
    'wing_extend':  ( 22,   3,   9,  -4,  4,  7, -2,   8, 13),
    'wing_float':   ( 17,   5,   6,   4, 10, 11,  0,   9, 14),
    'wing_settle':  (  8,   0,   5,  11,  8, 14,  2,   6, 11),
    'wing_release': ( -3,  -5,   2,  20, 12, 20,  3,   7, 10),
    'wing_return':  (-13, -14,  -4,  31, 16, 21,  7,   2,  8),
}

# The cape covers the fists in ordinary movement. Each curve joins the existing
# cloth edges above and below the hand, in coordinates relative to the anchor.
HANDS_IN_CAPE = {
    'walk1': (((-68, -43), (-55, -37), (-43, -34), (-39, -37)),
              ((-68, 57), (-61, 44), (-49, 47), (-40, 52))),
    'walk2': (((-68, -46), (-55, -40), (-44, -39), (-39, -43)),
              ((-68, 50), (-61, 39), (-48, 41), (-40, 45))),
    'walk3': (((-68, -51), (-56, -45), (-47, -41), (-41, -43), (-36, -46)),
              ((-68, 46), (-61, 36), (-46, 39), (-39, 46))),
    'walk4': (((-68, -52), (-56, -45), (-47, -40), (-41, -40), (-36, -43)),
              ((-68, 43), (-60, 34), (-46, 36), (-38, 40))),
    'run1': (((-94, -34), (-88, -31), (-74, -30), (-62, -32), (-56, -33)), ()),
    'run2': (((-94, -33), (-87, -31), (-72, -32), (-65, -35), (-58, -41)), ()),
    'run3': (((-94, -34), (-86, -32), (-73, -31), (-64, -30), (-58, -33)), ()),
    'run4': (((-91, -37), (-84, -34), (-68, -37), (-61, -35), (-56, -35)), ()),
    'run_push': (((-98, -43), (-90, -41), (-77, -39), (-65, -40), (-58, -42)), ()),
    'run_ready': (((-86, -29), (-78, -27), (-67, -30), (-55, -35), (-48, -35)), ()),
    'run_brake': (((-65, -58), (-56, -51), (-46, -50), (-36, -49)), ()),
    'run_settle': (((-65, -50), (-57, -44), (-46, -39), (-40, -41)),
                   ((-66, 53), (-59, 43), (-47, 44), (-40, 49))),
    'back': (((-66, -46), (-58, -42), (-47, -44), (-39, -47)),
             ((-66, 45), (-59, 42), (-47, 44), (-39, 47))),
    'back_walk': (((-70, -45), (-64, -39), (-56, -39), (-49, -44)), ()),
}

HEM_PATCH = {
    'walk1': ((-34, -53), (45, -54)),
    'walk2': ((-38, -53), (40, -55)),
    'walk3': ((-43, -54), (34, -55)),
    'walk4': ((-43, -54), (34, -55)),
    'run_settle': ((-39, -53), (41, -53)),
    'back': ((-44, -52), (42, -52)),
    'back_walk': ((-42, -61),),
}


def anchored_crop(image, anchor_x, anchor_y):
    left, top, right, bottom = image.getbbox()
    return image.crop((left, top, right, bottom)), anchor_x - left, anchor_y - top


def hide_hands(name, sprite, ax, ay):
    art = np.array(sprite)
    x = np.arange(sprite.width)[None, :] - ax
    y = np.arange(sprite.height)[:, None] - ay
    original = art.copy()
    for cx, cy in HEM_PATCH.get(name, ()):
        offset = 16 if cx < 0 else -16
        sample_x = np.clip(np.arange(sprite.width) + offset, 0, sprite.width - 1)
        sample_y = np.minimum(np.arange(sprite.height) + 8, sprite.height - 1)
        plaid = original[sample_y[:, None], sample_x, :3].astype(np.int16)
        patch = np.clip((1.14 - np.hypot((x - cx) / 11, (y - cy) / 8.5)) * 9, 0, 1)
        patch *= (plaid[:, :, 2] > plaid[:, :, 0] + 12)
        art[:, :, :3] = np.rint(art[:, :, :3] * (1 - patch[:, :, None])
                                + plaid * patch[:, :, None])
    for side, curve in zip((1, -1), HANDS_IN_CAPE[name]):
        if not curve:
            continue
        rows, limits = np.array(curve).T
        boundary = PchipInterpolator(rows, limits)(np.clip(y, rows[0], rows[-1]))
        coverage = np.clip(side * (x - boundary) + 0.5, 0, 1)
        cut_strength = np.clip(np.minimum(y - rows[0], rows[-1] - y) / 2, 0, 1)
        coverage = 1 - (1 - coverage) * cut_strength
        removed = (coverage < 0.5) & (art[:, :, 3] >= 150)
        art[:, :, 3] = np.rint(art[:, :, 3] * coverage).astype(np.uint8)
        distance = distance_transform_edt(~removed)
        ink = np.clip(4.7 - distance, 0, 1)[:, :, None]
        art[:, :, :3] = np.rint(art[:, :, :3] * (1 - ink) + (17, 20, 30) * ink)
    if name == 'run_ready':
        # The other fist is fully inside the cape. Restore the solid fold.
        patch = np.clip((1.12 - np.hypot((x - 30) / 16, (y + 64) / 15)) * 10, 0, 1)
        art[:, :, :3] = np.rint(art[:, :, :3] * (1 - patch[:, :, None])
                                + (75, 70, 81) * patch[:, :, None])
    art[art[:, :, 3] == 0] = 0
    return anchored_crop(Image.fromarray(art), ax, ay)


def deform(pose, source_point):
    """Sample local deformations in the figure's coordinate system at bake time."""
    sprite, ax, ay = pose
    pad = 104
    canvas = Image.new('RGBA', (sprite.width + pad * 2, sprite.height + pad * 2))
    canvas.paste(sprite, (pad, pad))
    ax += pad
    ay += pad

    def source(x, y):
        sx, sy = source_point(x - ax, y - ay)
        return sx + ax, sy + ay

    mesh = []
    for y in range(0, canvas.height, 6):
        bottom = min(y + 6, canvas.height)
        for x in range(0, canvas.width, 6):
            right = min(x + 6, canvas.width)
            corners = ((x, y), (x, bottom), (right, bottom), (right, y))
            mesh.append(((x, y, right, bottom), tuple(value for corner in corners for value in source(*corner))))
    art = canvas.transform(canvas.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    return anchored_crop(art, ax, ay)


# Mask pitch, leading shoulder, cloth trail, tuck and alternating kick.
# The five strokes deliberately lead with the cloth and follow with the feet.
SWIM = {
    'swim_float1': (0, 0, 30, 31, 0),
    'swim_float2': (1, -1, 34, 33, 2),
    'swim_float3': (0, 0, 32, 32, -1),
    'swim_1': (-5, -5, 37, 43, -9),
    'swim_2': (-2, -3, 49, 38, 7),
    'swim_3': (2, 1, 60, 32, 15),
    'swim_4': (3, 0, 54, 36, 6),
    'swim_5': (-2, -3, 41, 42, -6),
    'swim_entry1': (32, 0, 55, 57, 6),
    'swim_entry2': (22, 0, 49, 49, 3),
    'swim_entry3': (11, 0, 42, 40, 0),
    'swim_entry4': (4, 0, 35, 35, 0),
}


def swim(pose, pitch, shoulder, trail, tuck, kick):
    angle = radians(pitch)

    def source(x, y):
        neck = y + 101
        head = 1 - smooth((neck + 11) / 32)
        cloth = smooth((neck + 1) / 60)
        feet = smooth((y + 76) / 38)
        split = max(-1, min(1, (x - trail * cloth - 12) / 20))
        braid = smooth((x - 18) / 41) * smooth((y + 179) / 68) * (1 - cloth)
        return (x + head * (x * (cos(angle) - 1) + neck * sin(angle))
                - shoulder - trail * cloth - braid * trail * 0.42 - feet * kick * split * 0.58,
                y + head * (neck * (cos(angle) - 1) - x * sin(angle))
                + tuck * cloth + kick * feet * split * 0.36)

    return deform(pose, source)


def cling(pose, press, gather, flare):
    def source(x, y):
        # Bring the bowed mask and shoulder in toward the wall. The bent legs
        # and the curl bear the subtle follow-through while the mask stays put.
        body = smooth((y + 132) / 34)
        lower = smooth((y + 92) / 64)
        rear = smooth((x + 5) / 58)
        knee = smooth((x + 15) / 26) * smooth((y + 49) / 30)
        curl = smooth((x - 12) / 54) * smooth((y + 169) / 87) * (1 - lower)
        return (x + 4 + body * (press + x * 0.13) + lower * (15 + gather * rear) - curl * flare,
                y + lower * (9 + rear * gather * 0.55) + knee * (9 + gather * 0.2) - press * body * 0.28)

    return deform(pose, source)


def brace_against_wall(pose, pitch=0, recoil=0):
    """Lean the lower body toward the wall on the braid side of this drawing."""
    image, ax, ay = pose
    neck = -119
    angle = radians(pitch)
    c, s = cos(angle), sin(angle)

    def source(x, y):
        body = smooth((y - neck) / 55)
        braid = smooth((x - 39) / 25) * (1 - smooth((y + 96) / 23))
        hold = body * (1 - braid)
        feet = smooth((y + 64) / 44)
        shift = hold * (20 + 27 * feet)
        head = 1 - smooth((y + 133) / 39)
        brow = y + 175
        return ((x + 8 - shift) * (1 + .18 * hold) - 8 + head*((c - 1)*x + s*brow),
                y + feet*(7 + 3*smooth((x + 8) / 46)) + head*((c - 1)*brow - s*x - recoil))

    body, bx, by = deform(pose, source)
    if pitch == 0 and recoil == 0:
        art = Image.new('RGBA', image.size)
        art.alpha_composite(body, (ax-bx, ay-by))
        art.paste(image.crop((0, 0, image.width, ay+neck-4)), (0, 0))
        return art, ax, ay

    # Pad both sides equally when a tilted curl exceeds the old rectangle.
    # UV mirroring then uses exactly the same horizontal midpoint.
    side = max(0, bx-ax, (body.width-bx)-(image.width-ax))
    top = max(0, by-ay)
    bottom = max(0, (body.height-by)-(image.height-ay))
    art = Image.new('RGBA', (image.width + 2*side, image.height + top + bottom))
    art.alpha_composite(body, (ax+side-bx, ay+top-by))
    return art, ax+side, ay+top


def release(pose, pitch, kick):
    angle = radians(pitch)

    def source(x, y):
        neck = y + 105
        foot = smooth((y + 71) / 56)
        return (x * cos(angle) + neck * sin(angle) - kick * foot,
                neck * cos(angle) - x * sin(angle) - 105 + 10 * foot)

    return deform(pose, source)


def jump_poses(pose, raised):
    # Rotate the mask around its centre. The neck follows the leading shoulder,
    # while the hem and shoes trail independently of the direction of travel.
    ink_width = edge_ink_width(pose[0])
    for name, params in {**JUMP_POSES, **WING_JUMP_POSES}.items():
        pitch, lead, lift, hem, spread, front, back, trail, split = params
        angle = radians(pitch)
        c, s = cos(angle), sin(angle)

        def source(x, y):
            mask = 1 - smooth((y + 126 + lift) / 51)
            feet = smooth((y + 57) / 53)
            near = 1 - smooth((x - trail + 12) / 24)
            tail = smooth((x + 8) / (65 + spread))
            cloth = smooth((y + 118) / 55) * (1 - feet) * tail
            dx, dy = x - lead, y + 167 + lift
            shoulder = (1 - mask) * (1 - feet)
            return (
                x + mask * (c*dx + s*dy - x) - shoulder*lead*.39
                - cloth*spread + feet*(split*(near-.5) - trail),
                y + mask * (c*dy - s*dx - 167 - y) + shoulder*lift*.38
                + cloth*hem + feet*(front*near + back*(1-near)),
            )

        base = raised if name in ('wing_kick', 'wing_extend', 'wing_float', 'wing_settle') else pose
        yield name, *match_ink(*deform(base, source), reference_width=ink_width)


def scream_look_up(pose):
    """Paint the raised gaze on the standing mask without changing its contour."""
    image, ax, ay = pose
    fill = image.crop((ax, 0, ax+1, image.height)).resize(image.size)
    sockets = Image.new('L', image.size)
    eyes = Image.new('RGBA', (image.width*3, image.height*3))
    socket_draw = ImageDraw.Draw(sockets)
    eye_draw = ImageDraw.Draw(eyes)
    raised_socket = (
        (-15, 0), (-14, -4), (-11, -7), (-6, -9), (0, -11),
        (6, -12), (11, -10), (14, -7), (15, -3), (14, 2),
        (11, 6), (6, 9), (0, 11), (-6, 11), (-11, 8), (-14, 4),
    )
    for side in (-1, 1):
        x = ax + side*23
        socket_draw.ellipse((x-13, ay-190, x+13, ay-142), fill=255)
        eye_draw.polygon([(3*(x-side*dx), 3*(ay-177+dy)) for dx, dy in raised_socket], fill='#171619')
    art = Image.composite(fill, image, sockets.filter(ImageFilter.GaussianBlur(.65)))
    art.alpha_composite(eyes.resize(art.size, Image.Resampling.LANCZOS))
    scale = .94
    size = round(art.width*scale), round(art.height*scale)
    return art.resize(size, Image.Resampling.LANCZOS), round(ax*scale), round(ay*scale)


def compact_scream_body(pose, collar, scale, foot_lift):
    # Compress below the mask. The inverse map above the collar is a translation,
    # so changing the body proportions cannot shorten the head or horns.
    shoulder_shift = round(-collar*(1-scale)) - foot_lift
    new_collar = collar + shoulder_shift

    def source(x, y):
        above = min(0, y-new_collar)
        below = max(0, y-new_collar)
        return x, collar + above + below/scale

    return deform(pose, source)


def scream_poses(front, rise, armed_rise):
    front = scream_look_up(front)
    ink_width = edge_ink_width(front[0])
    # Hold the mask as one piece. The fixed collar and the weighted pleats
    # give the spell a narrow opening and a wide, asymmetric peak.
    for name, lift, spread, left, right, drift, hair in (
        ('scream_open', -1, .10, 5, 9, 0, 3),
        ('scream_hold1', 8, .72, 13, 48, 7, 21),
        ('scream_hold2', 5, .56, 39, 17, -6, 30),
        ('scream_hold3', 7, .65, 21, 40, 4, 17),
    ):
        def source(x, y):
            head = 1 - smooth((y + 108) / 22)
            cloth = smooth((y + 116) / 43) * (1 - head)
            left_fold = smooth((-x-6) / 51) * (1 - .22*smooth((-x-53)/23))
            right_fold = smooth((x-3) / 58) * (1 - .25*smooth((x-57)/25))
            panel = smooth((abs(x)-13) / 25)
            braid = smooth((x-44) / 23) * smooth((y+168) / 45) * (1-smooth((y+82)/24))
            tuck = smooth((y+108)/18) * (1-smooth((y+77)/34))
            return (x / (1 + spread*cloth*panel) - drift*cloth*panel - braid*hair*.64,
                    y + lift*(head + tuck*.65) + cloth*(left*left_fold + right*right_fold)
                    + braid*hair*.58)

        figure = compact_scream_body(deform(front, source), -108, .69, 12)
        yield name, *match_ink(*figure, reference_width=ink_width)

    ink_width = edge_ink_width(rise[0])
    # Switch to the drawn three-quarter mask on the original turn-out frame.
    # The clothes are still high on that frame, then drop back into the jump.
    for name, tilt, x_shift, hem_lift, tuck, scale, lift in (
        ('scream_release', -6, 4, 28, 7, .82, 7),
        ('scream_air', 0, 2, 15, 3, .95, 2),
    ):
        angle = radians(tilt)
        c, s = cos(angle), sin(angle)

        def source(x, y):
            head = 1 - smooth((y+105)/24)
            neck = y + 111
            cloth = smooth((y+112)/54) * (1 - head)
            rear = smooth((x+5)/61)
            feet = smooth((y+44)/39)
            return (x + head*((c-1)*x + s*neck - x_shift) - hem_lift*.40*cloth*rear - 5*feet,
                    y + head*((c-1)*neck - s*x) + hem_lift*cloth*rear + tuck*feet)

        body = armed_rise if name == 'scream_air' else rise
        figure = compact_scream_body(deform(body, source), -99, scale, lift)
        frame = match_ink(*figure, reference_width=ink_width)
        yield name, *frame


def shriek_poses(front, rise):
    front = scream_look_up(front)
    ink = edge_ink_width(front[0])
    shadow = shade_caster(front, .97, front=True)
    # The native first void frame opens wide, then pulls the cloth in and
    # alternates which side curls upward during the sustained scream.
    for name, spread, lift, twist, phase in (
        ('shriek_burst', 226, 10, 0, .4),
        ('shriek_draw',  161, 14, 4, 2.1),
        ('shriek_left',  145, 11, -5, 3.6),
        ('shriek_right', 145, 12, 5, 5.3),
    ):
        def source(x, y):
            mask = 1 - smooth((y + 119) / 38)
            robe = smooth((y + 110) / 47)
            feet = smooth((y + 42) / 39)
            curl = smooth((x - 39) / 33) * smooth((y + 157) / 51) * (1-feet)
            # The head stays readable as the torso rises and the loose hair
            # follows the rotation at the collar.
            horn = mask * (1 - smooth((y + 224) / 33))
            return (x * (1 + .11 * mask + .20 * horn) - twist * robe - curl * phase,
                    y + mask * lift + feet * 7 + curl * (13 + twist))

        figure = compact_scream_body(deform(shadow, source), -105, .62, 11)
        figure = match_ink(*figure, reference_width=ink)
        yield name, *void_cloak(figure, spread, phase)

    # The sideways mask returns in the same grey beat as the source animation.
    ink = edge_ink_width(rise[0])

    def turn_out(x, y):
        shoulder = smooth((y+121)/42)
        hem = shoulder * (1-smooth((y+50)/35))
        tail = smooth((x-16)/54)
        return x - tail*hem*22, y + tail*hem*19

    exit_pose = compact_scream_body(deform(rise, turn_out), -99, .83, 3)
    exit_pose = shade_caster(match_ink(*exit_pose, reference_width=ink), .61)
    yield 'shriek_release', *cloak_ribbons(exit_pose, (
        (9, INK, (24,-78), ((51,-69),(90,-50),(113,-82))),
        (6, MOSS, (29,-62), ((53,-59),(65,-53),(90,-61))),
    ))


def leg_width_scale(y):
    return 1 + 0.76 * smooth((y + 58) / 50)


def compact_legs(pose):
    def source(x, y):
        return x * leg_width_scale(y), y

    return deform(pose, source)


def dream_keys(standing, rear):
    return (
        (standing, False, 'dream_draw', (
            ((-15, -87), -109,  0, -1,  2,  0),
            ((-45,-100), -154,  0,  2,  4,  1),
            ((-34, -96), -165,  0,  1,  8,  4),
            (( 34, -87),   21,  0, -2, 11,  7),
        )),
        (rear, True, 'dream_charge', (
            ((88, -54), -8, 0, 0, 16,  4),
            ((89, -55), -3, 0, 0, 11,  8),
            ((89, -55), -8, 0, 0, 17, 12),
            ((90, -56), -6, 0, 0, 25,  9),
            ((89, -61),  -2,  0, 0, 14,  5),
            ((89, -79), -88, 33, 0, 12, 13),
            ((89, -85), -76, 34, 0, 18, 16),
        )),
        (rear, True, 'dream_antic', (
            ((90,  -81),   4, 34, 1, 21, 16),
            ((88,  -81),   9, 46, 2, 16, 14),
            ((84, -108), -11, 42, 4, 22, 22),
            ((84, -119), -18, 45, 6, 25, 27),
            ((72, -123), -27, 45, 8, 27, 33),
        )),
        (standing, False, 'dream_cancel', (
            ((37, -57), 24, 0, 4, 8, 5),
            ((-9, -51), 74, 0, 2, 3, 2),
        )),
    )


def dream_nail_poses(standing, windup, swing):
    """Register Hazel's grip to the native hand path in 132 px per Unity unit."""
    rear = clear_rear_mitten(windup)
    # Position relative to the grounded pivot, projection angle/length, and
    # the separate pitch, cloak lift and curl response of each drawing.
    sequences = dream_keys(standing, rear)

    def shape(pose, pitch, cloth, curl, dip=0):
        c, s = cos(radians(pitch)), sin(radians(pitch))

        def source(x, y):
            neck = y + 113
            head = 1 - smooth((y + 121) / 31)
            trailing = smooth((x + 1) / 61)
            taper = 35 + 51 * smooth((x - 17) / 24)
            cape = smooth((y + 119) / 54) * (1 - smooth((y + 65) / taper))
            braid = smooth((x - 24) / 49) * smooth((y + 185) / 55) * (1 - cape)
            return (x + head*((c-1)*x + s*neck + dip*.25) - cape*cloth*trailing*.46 - braid*curl*.55,
                    y + head*((c-1)*neck - s*x - dip) + cape*cloth*trailing + braid*curl)

        return deform(pose, source)

    for pose, behind, prefix, keys in sequences:
        ink = edge_ink_width(pose[0])
        for i, (grip, tilt, length, pitch, cloth, curl) in enumerate(keys, 1):
            # The native anticipation lowers the mask into the swing while
            # the raised hand stays registered to the independently drawn glow.
            figure = shape(pose, pitch, cloth, curl, dip=max(0, pitch-2)*2 if behind else 0)
            figure = draw_dream_nail(figure, grip, tilt, length, behind)
            yield f'{prefix}{i}', *match_ink(*figure, reference_width=ink)

    for name, pose, pitch, cloth, curl in (
        ('dream_release1', swing, -7, 21, 13),
        ('dream_release2', swing, -4, 16, 9),
        ('dream_recover', standing, -2, 10, 5),
    ):
        yield name, *match_ink(*shape(pose, pitch, cloth, curl), reference_width=edge_ink_width(pose[0]))


def focus_poses(pose):
    """Hunch from a standing pose, then let the cape lift on the healing pulse."""
    ink = edge_ink_width(pose[0])
    for name, bow, dip, hem_lift, spread, follow in (
        ('focus_bend',    2, 2,  5,  0,  1),
        ('focus',         5, 7, 11,  3,  4),
        ('focus_gather',  5, 6, 17,  7,  6),
        ('focus_rebound', 3, 4, 24, 12, 10),
        ('focus_sweep',   2, 2, 37, 18, 13),
        ('focus_flare',   1, 1, 47, 22, 14),
    ):
        c, s = cos(radians(bow)), sin(radians(bow))

        def source(x, y):
            neck = y + 118
            head = 1 - smooth((y + 127) / 35)
            rear = smooth((x - 6) / 49)
            # The loose outside edge sweeps farther than the cloth above the
            # shoes. Give that edge room to lift without doubling the hem.
            hem_taper = 34 + 55 * smooth((x - 18) / 22)
            cape = smooth((y + 120) / 61) * (1 - smooth((y + 65) / hem_taper))
            braid = smooth((x - 25) / 52) * smooth((y + 179) / 55) * (1 - cape)
            return (x + head * ((c - 1) * x + s * neck + dip*.5)
                    - cape * rear * spread - braid * follow*.55,
                    y + head * ((c - 1) * neck - s * x - dip)
                    + cape * rear * hem_lift + braid * follow*.7)

        yield name, *match_ink(*deform(pose, source), reference_width=ink)


def shadow_quake(pose, strength, tones=((9, 38, 94), (8, 31, 80), (17, 65, 116))):
    sprite, ax, ay = pose
    pixels = np.array(sprite)
    rgb = pixels[:, :, :3].astype(np.float32)
    r, g, b = rgb.transpose(2, 0, 1)
    light = (.28*r + .53*g + .19*b) / 255
    ink = np.stack([np.interp(light, (0, .45, 1), shades) for shades in tones], axis=2)
    pale_mask = (r > 170) & (g > 141) & (r > b+3) & (pixels[:, :, 3] > 185)
    sockets = binary_fill_holes(pale_mask) & (light < .36)
    gleam = Image.fromarray(sockets.astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(.8))
    lens = (np.asarray(gleam) / 255)[:, :, None] * min(1, max(0, (strength-.4)/.5))
    ink = ink * (1-lens) + (174, 252, 209) * lens
    pixels[:, :, :3] = np.rint(rgb * (1-strength) + ink * strength)
    return Image.fromarray(pixels), ax, ay


def normal_pickup_poses(standing):
    ink = edge_ink_width(standing[0])
    # Follow the original bow, deep crouch and small rebound in clip order.
    # The trailing cloth and curl settle after the mask reaches its lowest point.
    for name, pitch, forward, dip, hem, follow in (
        ('pickup_nod',      2,  1,  2,  1, 0),
        ('pickup_lower',    7,  5,  7,  4, 0),
        ('pickup_lean',    16, 11, 14,  9, 2),
        ('pickup_crouch',  25, 17, 23, 16, 4),
        ('pickup_low',     33, 24, 32, 24, 6),
        ('pickup_recoil',  29, 22, 28, 21, 9),
        ('pickup_pause',   21, 16, 20, 14, 7),
    ):
        c, s = cos(radians(pitch)), sin(radians(pitch))

        def source(x, y):
            # Flex from the ankle into the shoulder without moving the soles.
            weight = smooth((-y - 7) / (111 - dip))
            body_x = x + forward * weight
            body_y = y - dip * weight
            neck_x, neck_y = body_x + 8, body_y + 120
            mask_x = c * neck_x - s * neck_y
            mask_y = s * neck_x + c * neck_y
            head = 1 - smooth((mask_y - 6) / 68)
            cloth = smooth((body_y + 117) / 37) * (1 - smooth((body_y + 55) / 27))
            trail = smooth((body_x - 1) / 55) * cloth
            curl = (smooth((mask_x - 49) / 30) * smooth((mask_y + 54) / 32)
                    * (1 - smooth((mask_y - 45) / 32)))
            return (body_x + head * (mask_x - neck_x) - hem * trail - follow * curl,
                    body_y + head * (mask_y - neck_y) + .55 * hem * trail + .45 * follow * curl)

        figure, ax, ay = match_ink(*deform(standing, source), reference_width=ink)
        yield name, figure, ax, ay

    # All three brightness frames use the same held silhouette as the item prompt.
    rgba = np.array(figure)
    rgb = rgba[:, :, :3]
    white_shift = np.array((255, 249, 248)) - rgb
    light = np.array([.52 + .48 * smooth((ay - y - 32) / 125)
                      for y in range(figure.height)])[:, None, None]
    for index, amount in enumerate((.32, .72, .18), 1):
        flashed = rgba.copy()
        flashed[:, :, :3] = np.rint(rgb + white_shift * light * amount)
        flashed[flashed[:, :, 3] == 0] = 0
        yield f'pickup_flash{index}', Image.fromarray(flashed), ax, ay


def pickup_poses(standing, front):
    ink = edge_ink_width(standing[0])
    planted, sx, sy = match_ink(*standing, reference_width=ink)
    shoes = planted.crop((sx-38, sy-24, sx+34, sy+5))
    settled = {}
    for name, pitch, dip, wind, hand in (
        ('pickup_ready',  4,  3,  2, None),
        ('pickup_bend',  12, 13,  7, (-33, -55)),
        ('pickup_hold',  17, 21, 10, (-36, -47)),
        ('pickup_land',  20, 28, 13, (-38, -40)),
    ):
        c, s = cos(radians(pitch)), sin(radians(pitch))

        def source(x, y):
            mask = 1 - smooth((y + 130) / 38)
            torso = 1 - smooth((y + 101) / 75)
            hem = smooth((y + 121) / 61) * (1 - smooth((y + 48) / 20))
            rear = smooth((x + 4) / 67)
            curl = smooth((x - 29) / 46) * smooth((y + 183) / 53) * (1 - hem)
            neck = y + 119
            return (x + torso*dip*.42 + mask*((c-1)*x + s*neck) - hem*rear*wind*.76 - curl*wind*.46,
                    y - torso*dip + mask*((c-1)*neck - s*x) + hem*rear*wind + curl*wind*.36)

        image, ax, ay = deform(standing, source)
        if hand is not None:
            pad = 14
            art = Image.new('RGBA', (image.width+pad*2, image.height))
            art.alpha_composite(image, (pad, 0))
            ax += pad
            layer = Image.new('RGBA', (art.width*3, art.height*3))
            brush = ImageDraw.Draw(layer)

            def point(x, y):
                return 3*(ax+x), 3*(ay+y)

            x, y = hand
            arm = [point(-22-dip*.33, -97+dip), point(x+8, y-13), point(x, y)]
            brush.line(arm, fill='#1b1923', width=47, joint='curve')
            brush.line(arm, fill='#49434e', width=33, joint='curve')
            brush.ellipse((*point(x-8, y-7), *point(x+7, y+8)), fill='#3c3540',
                          outline='#1b1923', width=6)
            brush.line([point(x-3, y-4), point(x-6, y+1)], fill='#6c626c', width=5)
            art.alpha_composite(layer.resize(art.size, Image.Resampling.LANCZOS))
            image = art
        figure, ax, ay = match_ink(*anchored_crop(image, ax, ay), reference_width=ink)
        figure.paste(shoes, (ax-38, ay-24))
        settled[name] = figure, ax, ay
        yield name, *settled[name]

    def glint(pose, origin, radius, alpha):
        image, ax, ay = pose
        image = image.copy()
        light = Image.new('RGBA', image.size)
        ox, oy = ax+origin[0], ay+origin[1]
        ImageDraw.Draw(light).ellipse((ox-radius, oy-radius, ox+radius, oy+radius),
                                      fill=(238, 250, 221, alpha))
        image.alpha_composite(light.filter(ImageFilter.GaussianBlur(radius*.56)))
        return image, ax, ay

    ink = edge_ink_width(front[0])
    floating = {}
    for name, tuck, spread, gust in (
        ('pickup_float', 3, .06, 2),
        ('pickup_fold', 12, .05, 6),
        ('pickup_open', 7, .34, 19),
        ('pickup_drift', 6, .28, 14),
    ):
        def source(x, y):
            foot = smooth((y+62) / 43)
            cloth = smooth((y+124) / 43) * (1-foot)
            wing = smooth((abs(x)-10) / 44)
            curl = smooth((x-35) / 41) * smooth((y+175) / 58) * (1 - cloth)
            return x/(1 + cloth*spread*wing) - curl*gust*.2, y + tuck*foot + cloth*gust*wing + curl*gust*.49

        floating[name] = match_ink(*deform(front, source), reference_width=ink)
        yield name, *floating[name]
    yield 'pickup_pulse', *glint(floating['pickup_open'], (0, -113), 22, 126)
    yield 'pickup_shadow', *shadow_quake(floating['pickup_open'], .94)
    yield 'pickup_shadow_fade', *shadow_quake(settled['pickup_hold'], .44)


QUAKE_INK = ((5, 15, 34), (6, 18, 42), (11, 26, 50))


def quake_coat(pose, reach, lift, phase):
    """The fold skims the floor, then rolls up as Hazel lifts her shoulders."""
    ribbons = []
    for side in (-1, 1):
        shades = (INK, JADE, INK_FOLD) if side < 0 else (MOSS, INK, INK_FOLD)
        for i, (root_y, length, scale, width) in enumerate((
            (-64, .76, 1., 8), (-48, 1., .53, 13), (-33, .88, .23, 15),
        )):
            end = length * reach * (1 + .11*side)
            tip_y = -23-lift*scale + 10*sin(phase+side*.9+i*.81)
            path = ((side*end*.40, root_y+15), (side*end*.76, tip_y+16), (side*end, tip_y))
            ribbons.append((min(width, reach*.15), shades[i], (side*22, root_y), path))
    return cloak_ribbons(pose, ribbons)


def quake_poses(rise, tuck, dive, land):
    def crouch(pose, pivot, height, knee_travel, spread, lift):
        # Shorten below the neck without flattening the eyes or sliding the sole.
        collar = pivot * height

        def source(x, y):
            weight = smooth((y-collar+8) / 53)
            skirt = weight * (1 - smooth((y+27) / 23))
            rear = smooth((x-16) / 52) * (1 - skirt)
            sy = pivot + min(0, y-collar) + max(0, y-collar)/height
            return x / (1 + skirt*spread) - knee_travel*weight, sy + rear*lift

        return deform(pose, source)

    for i, (pose, collar, height, knees, spread, curl, shade, reach) in enumerate((
        (rise, -110, .95, 2, .03, 1, .06, 0),
        (rise, -108, .85, 6, .07, 7, .24, 0),
        (rise, -105, .74, 8, .11, 13, .57, 68),
        (tuck, -91, .92, 2, .09, 13, .83, 82),
        (tuck, -91, .86, 3, .12, 20, .98, 101),
    ), 1):
        figure = match_ink(*crouch(pose, collar, height, knees, spread, curl))
        yield f'quake_antic{i}', *figure
        shadow = shadow_quake(figure, shade, QUAKE_INK)
        if reach:
            shadow = cloak_ribbons(shadow, (
                (10, INK, (30,-106), ((69,-123),(reach*.80,-164),(reach,-188-5*i))),
                (8, MOSS, (28,-80), ((62,-73),(reach*.90,-120),(reach+15,-129-6*i))),
                (8, INK_FOLD, (-14,-101), ((-57,-98),(-reach*.64,-121),(-reach*.67,-118-8*i))),
            ))
        yield f'quake_shadow_antic{i}', *shadow

    def section(pose, outline):
        image, ax, ay = pose
        mask = Image.new('L', (image.width*3, image.height*3))
        ImageDraw.Draw(mask).polygon([(3*(ax+x), 3*(ay+y)) for x, y in outline], fill=255)
        isolated = Image.composite(image, Image.new('RGBA', image.size),
                                   mask.resize(image.size, Image.Resampling.LANCZOS))
        return anchored_crop(isolated, ax, ay)

    cloak = section(dive, ((-84, -34), (-61, -45), (-47, -60), (-38, -78),
                           (-14, -84), (14, -89), (46, -99), (130, -101),
                           (130, 30), (-120, 30)))
    head = section(tuck, ((-135, -270), (134, -270), (134, -94), (74, -94),
                          (64, -109), (53, -111), (39, -112), (33, -101),
                          (25, -93), (11, -87), (-11, -87), (-32, -90),
                          (-49, -108), (-67, -119), (-135, -119)))
    center = (230, 256)
    for i, (pitch, nod, flick) in enumerate(((61, 9, 19), (67, 15, 28), (64, 11, 23)), 1):
        cloth, ax, ay = cloak
        canvas = Image.new('RGBA', (460, 512))
        canvas.alpha_composite(cloth, (center[0]-ax+87, center[1]-ay+42))
        art = canvas.rotate(pitch, Image.Resampling.BICUBIC, center=center)

        def swept_hair(x, y):
            tail = smooth((x-27) / 52) * smooth((y+181) / 69)
            return x + tail*flick*.28, y + tail*flick

        face, ax, ay = deform(head, swept_hair)
        portrait = Image.new('RGBA', art.size)
        portrait.alpha_composite(face, (center[0]-ax+16, center[1]-ay+139))
        art.alpha_composite(portrait.rotate(nod, Image.Resampling.BICUBIC, center=center))
        figure = anchored_crop(art, center[0]+7, center[1]+59)
        yield f'quake_dive{i}', *figure
        sway = (0, -28, 21)[i-1]
        dark = shadow_quake(figure, .97, QUAKE_INK)
        yield f'quake_shadow_dive{i}', *cloak_ribbons(dark, (
            (13, INK, (-12,-124), ((-72,-200),(-46+sway,-258),(-87+sway,-309))),
            (17, INK_FOLD, (22,-133), ((-23,-196),(54+sway,-286),(7+sway,-370))),
            (12, JADE, (21,-111), ((61,-192),(11+sway,-260),(49+sway,-332))),
            (14, INK, (32,-126), ((95,-192),(67+sway,-259),(90+sway,-287))),
            (7, MOSS, (-17,-108), ((-52,-147),(-79+sway,-202),(-52+sway,-251))),
        ))

    for name, pose, pivot, height, spread, curl, shade, reach, lift, phase in (
        ('quake_impact', tuck, -93, .72, .14, 12, 0, 0, 0, 0),
        ('quake_press', tuck, -93, .53, .36, 5, 0, 0, 0, 0),
        ('quake_lift', tuck, -93, .81, .13, -4, 0, 0, 0, 0),
        ('quake_stand', land, -109, .92, .05, -3, 0, 0, 0, 0),
        ('quake_shadow_hit', tuck, -93, .71, .23, 17, .98, 138, 103, .3),
        ('quake_shadow_press', tuck, -93, .51, .42, 11, .97, 204, 33, 1.3),
        ('quake_shadow_surge', tuck, -93, .73, .50, 19, .95, 224, 58, 2.6),
        ('quake_shadow_rebound', tuck, -93, .76, .37, 15, .88, 172, 88, 3.7),
        ('quake_shadow_lift', tuck, -93, .83, .24, 14, .73, 121, 66, 4.7),
        ('quake_shadow_clear', land, -109, .91, .12, 4, .32, 53, 18, 5.6),
    ):
        figure = match_ink(*crouch(pose, pivot, height, 0, spread, curl))
        # Match the lowest point of the landing drawing to the game's ground
        # pivot. The mask and cloth compress above that point.
        image, px, _ = figure
        figure = image, px, image.height - 3
        if shade:
            figure = quake_coat(shadow_quake(figure, shade, QUAKE_INK), reach, lift, phase)
        yield name, *figure


def shade_dash_poses(poses):
    for name, source, width, height, far_eye in (
        ('down_dash_tip', 'quake_dive1', .91, .89, (48, 193, 13, 7)),
        ('down_dash_fast', 'quake_dive2', .81, .98, (46, 213, 13, 8)),
        ('down_dash_flow', 'quake_dive3', .86, .96, (47, 209, 13, 8)),
    ):
        image, ax, ay = poses[source]
        art = image.resize((round(image.width*width), round(image.height*height)),
                           Image.Resampling.LANCZOS)
        normal = art, round(ax*width), round(ay*height)
        yield name, *normal
        shadow = shadow_body(normal, .98, 1, far_eye)
        yield f'shade_{name}', *ink_stream(shadow, 117, width*8, downward=True)

    for name, source, darkness, glint, length, beat, sx, sy, smear in (
        ('shade_dash_open', 'dash',        .97, 1,   89, .4,  1, 1,    7),
        ('shade_dash_cast', 'dash_stream', .99, 1,  144, 1.6, 1.08, .87, 26),
        ('shade_dash_fast', 'dash_stream', .99, 1,  208, 2.7, 1.19, .66, 58),
        ('shade_dash_flow', 'dash_stream', .98, 1,  149, 4.2, 1.04, .83, 30),
        ('shade_dash_hold', 'dash',        .96, .9,  77, 5.5, 1, .99,   7),
        ('shade_down_open', 'quake_antic2', .98, 1,  43, 1.2, .94, .89, 0),
        ('shade_down_exit', 'air_fall',    .23, .29,  0, 0,   1, .94,   0),
    ):
        image, ax, ay = poses[source]
        image = image.resize((round(image.width*sx), round(image.height*sy)), Image.Resampling.LANCZOS)
        eye_y = 116 if source.startswith('dash') else 91
        far_eye = (round(10*sx), round(eye_y*sy), round(5*sx), round(13*sy))
        shaded = shadow_body((image, round(ax*sx), round(ay*sy)), darkness, glint, far_eye, smear)
        yield name, *(ink_stream(shaded, length, beat, downward=name == 'shade_down_open') if length else shaded)

    yield from blade_poses()


def blade_poses():
    for i, (length, thickness, bend) in enumerate(((370, 133, -.05), (492, 103, .06),
                                                   (458, 115, -.02)), 1):
        image, ax, ay = sharp_blade(length, thickness, bend)
        blade = anchored_crop(image, ax, ay)
        yield f'shade_blade{i}', *blade
        image, _, _ = blade
        vertical = image.transpose(Image.Transpose.ROTATE_90)
        vertical = vertical.resize((round(vertical.width*.82), round(vertical.height*.77)),
                                   Image.Resampling.LANCZOS)
        yield f'shade_down_blade{i}', vertical, vertical.width//2+7, vertical.height-1


def shade_soul_cast_poses(standing):
    # Shade Soul lifts into a grey mask, turns to void on release, and lets
    # the ribbons behind the shoulders fold back as the face clears.
    for name, darkness, glint, pitch, tuck, curl, tips in (
        ('soul_draw',    .64, .82, -9, 8, 18, ((88,-126),(105,-83),(80,-62),(89,-40))),
        ('soul_burst',   .98, 1., -5, 20, 49, ((243,-169),(272,-103),(227,-48),(185,-18))),
        ('soul_push',    .99, 1., 5, 18, -32, ((213,-140),(244,-130),(231,-72),(191,-44))),
        ('soul_stream',  .98, .96, 8, 15, 25, ((166,-107),(204,-145),(193,-51),(157,-34))),
        ('soul_release', .94, .88, 4, 10, -20, ((120,-97),(158,-114),(136,-65),(120,-45))),
        ('soul_recover', .18, .21, -3, 3, 0, ()),
    ):
        art = shadow_body(standing, darkness, glint, (10,91,5,13))
        c, s = cos(radians(pitch)), sin(radians(pitch))

        def source(x, y):
            neck = y+122
            head = 1 - smooth((y+129)/32)
            cloth = smooth((y+117)/49) * (1-smooth((y+52)/35))
            trailing = smooth((x+6)/65)
            hair = smooth((x-35)/40) * smooth((y+163)/58) * (1-cloth)
            feet = smooth((y+43)/40)
            return (x + head*((c-1)*x + s*neck) - cloth*trailing*tuck - hair*tuck*.75,
                    y + head*((c-1)*neck-s*x) + cloth*trailing*tuck*.78 + feet*tuck*.33)

        figure = compact_scream_body(deform(art, source), -107, .89, 3)
        if tips:
            ribbons = []
            roots = ((29,-96),(32,-83),(31,-66),(25,-54))
            styles = ((12, INK), (16, JADE), (19, INK_FOLD), (9, MOSS))
            for i, ((end_x,end_y), (x,y), (width,tone)) in enumerate(zip(tips, roots, styles)):
                s = 1 if i % 2 == 0 else -1
                path = ((x+.28*(end_x-x), y+s*curl), (end_x*.76, end_y-s*curl), (end_x,end_y))
                ribbons.append((min(width, .12*(end_x-x)), tone, (x,y), path))
            figure = cloak_ribbons(figure, ribbons)
        yield name, *figure


def compact_combat_poses(nail):
    """Keep the bare bodies alongside the armed up-slash follow-through."""
    with Image.open(COMBAT_ART / 'Hazel-combat.png') as image:
        sheet = image.convert('RGBA')
    scale = COMBAT_SCALE
    poses = [(0, column, name, COMBAT[0][column][1])
             for column, name in enumerate(('slash_ready', 'slash_swing', 'slash_follow', 'slash_return'))]
    poses.extend((1, column, name, origin_x) for column, (name, origin_x) in enumerate(COMBAT[1]))
    combat, bodies, grips = {}, {}, {}
    for row, column, name, origin_x in poses:
        bounds = (COMBAT_COLUMNS[column], COMBAT_ROWS[row], COMBAT_COLUMNS[column + 1], COMBAT_ROWS[row + 1])
        source, left, top = extract_sprite(sheet, bounds)
        floor = top + source.height
        size = round(source.width * scale), round(source.height * scale)
        figure = source.resize(size, Image.Resampling.LANCZOS)
        pose = retie_cherries((figure, round((origin_x - left) * scale), size[1]))
        figure, ax, ay = compact_legs(pose)
        bodies[name] = (figure, ax, ay)
        if name in ('slash_ready', 'slash_swing', 'up_ready', 'slash_up', 'up_return'):
            combat[name] = bodies[name]
            continue

        grip, tip = COMBAT_GRIPS[name]
        grip_x, grip_y = (grip[0] - origin_x) * scale, (grip[1] - floor) * scale
        x = ax + grip_x / leg_width_scale(grip_y)
        y = ay + grip_y
        grips[name] = (x-ax, y-ay)
        if name in ('slash_follow', 'slash_return'):
            continue
        reach = (x + (tip[0] - grip[0]) * scale, y + (tip[1] - grip[1]) * scale)
        equipped, offset_x, offset_y = equip_nail(figure, (0, 0), nail, (x, y), reach, nail_ink=3.6 * scale)
        combat[name] = (equipped, ax-offset_x, ay-offset_y)
    return combat, bodies, grips


def nail_art_body(pose, lean, dip, spread, trail, turn, collar=-114, blade=None):
    """Pivot the mask as a unit and compress the body over the planted stance."""
    angle = radians(-lean*.24)
    c, s = cos(angle), sin(angle)

    def source(x, y):
        head = 1-smooth((y-dip-collar-5)/34)
        torso = 1-smooth((y+52)/47)
        hem = smooth((y+99)/49)*(1-smooth((y+23)/23))
        feet = smooth((y+58)/44)
        sway = smooth((x-52)/53)*smooth((y+165)/63)
        curl = sway*(1-smooth((y+67)/27))
        body_x = x/(1+spread*(hem+.75*feet)) + .37*lean*torso
        body_y = y-dip*torso + lean*x*hem/185
        dx, dy = x+.46*lean, y-dip-collar
        head_x, head_y = (c*dx+s*dy)*(1+turn), c*dy-s*dx+collar
        return (body_x + (head_x-body_x)*head - trail*(curl+.40*sway*hem),
                body_y + (head_y-body_y)*head + .20*trail*curl)

    body, ax, original_ay = match_ink(*deform(pose, source), reference_width=edge_ink_width(pose[0]))
    ay = body.height-2
    if blade is None:
        return body, ax, ay

    nail, (grip_x, grip_y), (dx, dy) = blade
    # Register the nail to the hand after the same warp as the sleeve.
    x, y = grip_x, grip_y
    for _ in range(8):
        sx, sy = source(x, y)
        x, y = x+grip_x-sx, y+grip_y-sy
    hand = (ax+x, original_ay+y)
    art, left, top = equip_nail(body, (0,0), nail, hand, (hand[0]+dx,hand[1]+dy), nail_ink=3.6)
    return art, ax-left, ay-top


def cyclone_skirt(pose, left_reach, right_reach, phase):
    """Extend the cloth silhouette into a turn with staggered folds behind the torso."""
    body, ax, ay = pose
    pad = max(left_reach, right_reach)+4
    cloth = Image.new('RGBA', (2*(body.width+2*pad), 2*body.height))
    draw = ImageDraw.Draw(cloth)
    for side, reach, dip in ((-1,left_reach,phase), (1,right_reach,-phase)):
        if reach < 35:
            continue

        def at(points):
            return [(2*(pad+ax+side*x), 2*(ay+y)) for x,y in points]

        crest = -62+dip
        edge = curve((17,-76), ((reach*.42,-91),(reach*.69,crest-23),(reach,crest)),
                     ((reach*.80,crest-5),(reach*.76,crest+28),(reach*.51,-23)),
                     ((reach*.31,-17),(27,-23),(15,-32)))
        draw.polygon(at(edge), fill='#3f424f')
        draw.line(at(edge+[edge[0]]),fill='#191a22',width=6,joint='curve')
        fold = curve((24,-62), ((reach*.37,-56),(reach*.70,crest-8),(reach*.94,crest-2)),
                     ((reach*.72,crest+4),(reach*.66,crest+14),(reach*.53,crest+29)),
                     ((reach*.43,-35),(reach*.32,-35),(20,-39)))
        draw.polygon(at(fold),fill='#51596e')
        crease = curve((26,-50), ((reach*.55,-48),(reach*.72,crest+8),(reach*.86,crest+1)))
        draw.line(at(crease),fill='#666f86',width=3)
    art = cloth.resize((body.width+2*pad,body.height),Image.Resampling.LANCZOS)
    art.alpha_composite(body,(pad,0))
    return anchored_crop(art,pad+ax,ay)


def nail_art_poses(raw, combat, grips, nail):
    # Lean, dip, stance width, cloth follow and foreshortening are keyed to the
    # original eight Great Slash beats and five shorter Dash Slash beats.
    # Show the blade on the follow-through while the native arc is still
    # visible. The last standing recovery drawing has already lowered it.
    # The wrist stays behind the cape on the low sliding frame.
    grips = {**grips, 'dash_brake': (43, -62)}
    for prefix, beats, blade_vectors in (
        ('art_great', (
            ('slash_ready', -11, 4, .07, -5, .06),
            ('slash_ready', -22, 29, .21, -15, .13),
            ('slash_swing', 12, 7, .19, -12, .12),
            ('slash_swing', 42, 32, .29, 32, -.04),
            ('slash_follow', 36, 34, .31, 35, .05),
            ('slash_follow', 25, 25, .23, 23, .03),
            ('slash_return', 15, 15, .12, 12, .01),
            ('slash_return', 6, 6, .04, 4, .00),
        ), {5: (85, -82), 6: (104, -55)}),
        ('art_dash', (
            ('dash', 21, 2, .01, 25, .02),
            ('dash_stream', 30, 8, .08, 49, .03),
            ('dash_brake', 27, 10, .17, 39, .03),
            ('slash_follow', 24, 19, .14, 28, .03),
            ('slash_return', 10, 8, .03, 10, .00),
        ), {3: (112, 19), 4: (115, -16)}),
    ):
        for i, (name, *pose_key) in enumerate(beats, 1):
            pose = combat[name] if name in combat else raw[name]
            vector = blade_vectors.get(i)
            blade = (nail, grips[name], vector) if vector else None
            collar = {'dash':-57, 'dash_stream':-58, 'dash_brake':-67}.get(name,-114)
            yield f'{prefix}{i}', *nail_art_body(pose, *pose_key, collar=collar, blade=blade)

    for i, (name, reverse, lean, dip, spread, trail, turn, left, right, phase) in enumerate((
        ('slash_ready',  False, -7,  2, .10, -4, .05,  38,  58, -4),
        ('slash_ready',  False,-17, 32, .27, 19, .19,  53,  96, -9),
        ('back',         False, -8, 37, .34, 12, .06,  78, 116,-15),
        ('slash_swing',  False, 19,  4, .34, 38, .23, 106, 145, 10),
        ('front',        False,  3, 11, .43, 16, .02, 142,  94,  8),
        ('slash_swing',  True, -17, 10, .34, 36, .26, 153,  99,-13),
        ('back',         False, -5,  8, .39,-21, .03, 114, 152, -5),
        ('slash_ready',  False, 15, 12, .27, 32, .22,  85, 137, 14),
        ('slash_follow', True, -16, 29, .30, 22, .14, 128,  75, -9),
        ('front',        False,  1, 20, .19, -8, .10,  78,  84,  5),
        ('slash_return', False,  4,  3, .02,  3, .00,  25,  44,  3),
    ), 1):
        pose = combat[name] if name in combat else raw[name]
        body, ax, ay = nail_art_body(pose, lean, dip, spread, trail, turn)
        if reverse:
            body, ax = body.transpose(Image.Transpose.FLIP_LEFT_RIGHT), body.width-1-ax
        yield f'art_cyclone{i}', *cyclone_skirt((body,ax,ay),left,right,phase)


def down_transition(pose, recovering):
    """Pitch the three-quarter head halfway between flight and the front-on hit."""
    hem_travel, knee_lift = (14, 18) if recovering else (9, 13)

    def source(x, y):
        head = 1 - smooth((y + 119) / 52)
        hem = smooth((y + 101) / 64)
        knees = smooth((y + 61) / 46)
        return x + 5 * head - hem_travel * hem, y - 21 * head + 5 * hem + knee_lift * knees

    return match_ink(*deform(pose, source))


def downward_swings(nail, transition):
    with Image.open(DOWN_ART) as source:
        sprite, left, top = extract_sprite(source.convert('RGBA'), (0, 0, *source.size))
    scale = 0.215
    sprite = sprite.resize((round(sprite.width * scale), round(sprite.height * scale)),
                           Image.Resampling.LANCZOS)
    # Register the bent mask to the ordinary airborne mask, so the tuck lifts
    # the legs instead of sliding the whole figure down along the player.
    shift_x, shift_y = 13, 22
    ax = round((532 - left) * scale) + shift_x
    ay = round((1070 - top) * scale) + shift_y
    sprite, ax, ay = retie_cherries((sprite, ax, ay))
    ink_width = edge_ink_width(sprite)
    for name, key in DOWN_STRIKES.items():
        if key is None:
            yield name, *down_transition(transition, recovering=name == 'down_return')
            continue
        hem_lift, tuck, unfold, placement = key

        def source_point(x, y):
            hem = smooth((y + 88) / 54)
            trailing = smooth((x + 12) / 84)
            feet = smooth((y + 56) / 35)
            face = unfold * (1 - smooth((y + 115) / 43))
            return (x - hem_lift * hem * trailing * 0.48 + face * (5 + 0.07 * x),
                    y + hem_lift * hem * trailing + tuck * feet + 4 * face)

        body, bx, by = match_ink(*deform((sprite, ax, ay), source_point), reference_width=ink_width)
        if placement is not None:
            x, y, facing = placement
            grip = bx + x - shift_x, by + y - shift_y
            a = radians(facing)
            tip = grip[0] + DOWN_NAIL_LENGTH * cos(a), grip[1] + DOWN_NAIL_LENGTH * sin(a)
            body, offset_x, offset_y = equip_nail(body, (0, 0), nail, grip, tip, nail_ink=3.6)
            bx, by = bx - offset_x, by - offset_y
        yield name, body, bx, by


def flat_nail():
    # Trace the supplied outline as one pale shape. The blade shoulders flow
    # into a narrower rectangular grip, with no line crossing the fill.
    def curve(start, first, second, end):
        points = []
        for i in range(25):
            t = i / 24
            s = 1 - t
            points.append(tuple(round(s**3 * a + 3*s*s*t*b + 3*s*t*t*c + t**3*d)
                                for a, b, c, d in zip(start, first, second, end)))
        return points

    tip = (560, 88)
    upper = curve((114, 44), (224, 38), (449, 65), tip)
    lower = curve(tip, (438, 106), (232, 141), (115, 139))
    art = Image.new('RGBA', (568, 176))
    ImageDraw.Draw(art).polygon(
        [(18, 74), (111, 73), *upper, *lower, (111, 105), (18, 106)],
        fill='#d3d3d3',
    )
    return art, complex(64, 90), complex(*tip)


def lantern_poses(raw):
    idle = raw['lantern']
    ink = edge_ink_width(idle[0])
    for name, *key in BREATH_KEYS:
        yield 'lantern_' + name, *match_ink(*breathe(*idle, *key), reference_width=ink)

    for i, (base, wrist_x, wrist_y, swing, dip, follow, heel) in enumerate(LANTERN_STRIDE, 1):
        pose = raw[base]

        def source(x, y):
            torso = 1 - smooth((y + 80) / 43)
            tail = smooth((x - 19) / 51) * smooth((y + 168) / 58)
            tail *= 1 - smooth((y + 62) / 28)
            trailing_foot = smooth((x + 5) / 35) * smooth((y + 36) / 30)
            return (x + tail * follow * .35 + trailing_foot * heel * .55,
                    y - torso * dip - tail * follow + trailing_foot * heel)

        stride = deform(pose, source)
        yield f'lantern_run{i}', *match_ink(*lantern_in_hand(stride, wrist_x, wrist_y, swing),
                                           reference_width=edge_ink_width(pose[0]))


def legacy_poses():
    nail = flat_nail()
    raw = {name: retie_cherries(pose, rear=name in BACK_CARRY)
           for name, *pose in draw_poses(stowed_nail=False, nail=nail)}
    combat, combat_bodies, combat_grips = compact_combat_poses(nail)
    armed_rise = paint_stowed_nail(raw['rise'], SIDE_CARRY['rise'])
    prepared = []
    for name, pose in raw.items():
        if name in DOWN_STRIKES or name in ('wall', 'swim', 'focus'):
            continue
        if name in combat:
            pose = combat[name]
        elif name in GROUND_STRIKES:
            pose = compact_legs(pose)
        if name in HANDS_IN_CAPE:
            pose = hide_hands(name, *pose)
        if name in SIDE_CARRY:
            pose = paint_stowed_nail(pose, SIDE_CARRY[name])
        if name in BACK_CARRY:
            pose = paint_stowed_nail(pose, BACK_CARRY[name], rear=True)
        prepared.append((name, *pose))
    prepared.append(('slash_ready', *combat['slash_ready']))
    packed = finish_poses(prepared)
    packed.extend(lantern_poses(raw))
    packed.extend(dream_nail_poses(raw['idle'], combat['slash_ready'], combat_bodies['slash_swing']))
    standing = paint_stowed_nail(raw['idle'], SIDE_CARRY['idle'])
    packed.extend(focus_poses(standing))
    packed.extend(pickup_poses(standing, raw['front']))
    packed.extend(normal_pickup_poses(standing))

    packed.append(('slash_swing', *finish_pose('slash', *combat['slash_swing'])))
    packed.extend(nail_art_poses(raw, combat_bodies, combat_grips, nail))
    packed.extend(downward_swings(nail, raw['down']))
    raised = paint_stowed_nail(raw['up'], SIDE_CARRY['rise'])
    packed.extend(jump_poses(armed_rise, raised))
    packed.extend(scream_poses(raw['front'], raw['rise'], armed_rise))
    packed.extend(shriek_poses(raw['front'], raw['rise']))
    for name, key in SWIM.items():
        packed.append((name, *match_ink(*swim(raw['rise'], *key))))
    wall = paint_stowed_nail(raw['down'], SIDE_CARRY['down'])
    for name, press, gather, flare in (
        ('wall_hold1', 0, 10, 0), ('wall_hold2', 2, 15, 3),
        ('wall_hold3', 1, 12, 6), ('wall_hold4', -1, 7, 3),
        ('wall_load', 4, 23, 1),
    ):
        frame = match_ink(*cling(wall, press, gather, flare))
        if name == 'wall_load':
            packed.append((name, *brace_against_wall(frame, pitch=-6)))
            packed.append(('wall_impact', *brace_against_wall(frame, pitch=-10, recoil=5)))
        else:
            packed.append((name, *frame))
            packed.append((name.replace('hold', 'slide'), *brace_against_wall(frame)))
    for name, pitch, kick in (('wall_push', -19, 22), ('wall_release', -9, 12)):
        packed.append((name, *match_ink(*release(armed_rise, pitch, kick))))
    poses = {name: pose for name, *pose in packed}
    packed.extend(quake_poses(raw['rise'], poses['down_follow'], poses['dash_stream'], raw['land']))
    packed.extend(shade_dash_poses({name: pose for name, *pose in packed}))
    packed.extend(shade_soul_cast_poses(poses['air_fall']))
    packed.extend(grub_poses(poses['dash_stream'], poses['spring']))
    packed.extend(unn_poses(poses))
    packed.extend(motion_poses({name: pose for name, *pose in packed}, deform,
                               combat_bodies, combat_grips, nail, nail_art_body))
    # Construction drawings are still needed above for baking, but have no
    # runtime animation. Leave their space for the new movement frames.
    templates = {'run3', 'run4', 'slash_swing', 'slash_up', 'slash_return',
                 'down_follow', 'wall_hold2', 'wall_hold3', 'wall_hold4'}
    packed = accessory_follow([row for row in packed if row[0] not in templates], deform)
    return packed


def pack(output):
    from paint_master import repaint
    props = {prefix+str(i): (grip, tilt, length, behind)
             for _, behind, prefix, keys in dream_keys(None, None)
             for i, (grip, tilt, length, *_) in enumerate(keys, 1)}
    # Body layers use the original dash registration. No legacy head or
    # clothing pixels are sampled by the new character renderer.
    blank = Image.new('RGBA', (247, 190)), 146, 186
    bodies = {key: pose for key, *pose in unn_poses({'focus_bend': blank}, body_only=True)}
    bodies.update({key: pose for key, *pose in grub_poses(blank, blank)})
    packed = repaint(bodies, props, {**JUMP_POSES, **WING_JUMP_POSES}, quake_coat)
    packed.extend(blade_poses())
    # Bilinear sampling without mipmaps needs one transparent gutter pixel.
    write_atlas(output, packed, width=4096, max_height=4096, spacing=1)
    pack_unn_bubble(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    pack(parser.parse_args().output)

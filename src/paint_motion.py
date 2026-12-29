"""Secondary motion in local sprite pixels. Positive y points down, left is forward."""
from math import cos, radians, sin

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label, binary_dilation

from pack_v4 import smooth


def motion_poses(poses, deform, bodies, grips, nail, swing):
    def pose(base, pitch=0, dip=0, lead=0, trail=0, flare=0, lift=0, kick=0):
        image = poses[base] if isinstance(base, str) else base
        # Blend the rigid mask into the shoulders, leaving the soles planted.
        # The shorter sitting and landing drawings have a lower collar.
        centre = 163 + min(0, image[2] - 259)
        c, s = cos(radians(pitch)), sin(radians(pitch))

        def sample(x, y):
            dx, dy = x + lead, y + centre - dip
            head = 1 - smooth((dy - 48) / 36)
            torso = 1 - smooth((y + 74) / 67)
            hair = smooth((dx - 28) / 47) * smooth((dy + 12) / 59)
            hair *= 1 - smooth((dy - 87) / 32)
            hem = smooth((y + 91) / 39) * (1 - smooth((y + 36) / 32))
            foot = smooth((y + 49) / 46)
            side = smooth((x + 20) / 40)
            bx = x + lead * torso * .62 - flare * hem * (side - .45)
            by = y - dip * torso + flare * hem * (.23 + side * .42)
            return (bx + head * (c*dx + s*dy - bx) - trail*hair - kick*foot,
                    by + head * (c*dy - s*dx - centre - by) + trail*hair*.42
                    + foot * lift * (1 - side*.65))

        return deform(image, sample)

    # Heel contact, compression, rebound. Reuse the deep hold for long impacts.
    yield 'touch', *pose('land', -8, 0, 9, 14, 14)
    yield 'cushion', *pose('land', -6, 10, 6, -3, 6)
    yield 'impact', *pose('land', -15, 11, 12, 18, 12)
    yield 'crumple', *pose('land', -22, 17, 14, 9, 15)
    yield 'impact_hold', *pose('land', -18, 14, 13, -7, 7)
    yield 'stand_up', *pose('idle', -5, 14, 5, -6, 3)

    def step(base, left, right, bob, sway):
        # Replace the shoes below the plaid. Keep the curved hem and its ink.
        sprite, ax, ay = poses[base]
        body = sprite.copy()
        # Points along the lower edge, measured from the shoe pivot.
        edges = {
            'run1': [(-32,-25), (-13,-22), (3,-23), (20,-27), (36,-34), (52,-40)],
            'run2': [(-37,-45), (-27,-35), (-12,-32), (6,-33), (23,-37), (40,-40), (53,-44)],
            'run3': [(-35,-33), (-18,-26), (0,-26), (17,-30), (36,-36), (48,-42)],
            'run4': [(-35,-42), (-26,-35), (-9,-34), (7,-36), (26,-40), (38,-42), (50,-46)],
            'map': [(-42,-34), (-24,-28), (0,-25), (23,-27), (43,-34)],
        }
        edge = [(ax+x, ay+y) for x, y in edges[base]]
        # At each end overlap the surviving hem. Draw the trim and cutout at
        # the same resolution so the diagonal border has no staircase.
        area = (body.width*3, body.height*3)
        line = [(3*x, 3*y) for x, y in edge]
        cut = Image.new('L', area)
        ImageDraw.Draw(cut).polygon([*line, (line[-1][0], area[1]), (line[0][0], area[1])], fill=255)
        body.paste((0,0,0,0), (0,0,*body.size), cut.resize(body.size, Image.Resampling.LANCZOS))
        ink = Image.new('RGBA', area)
        ImageDraw.Draw(ink).line(line, fill='#100f16', width=15, joint='curve')
        body.alpha_composite(ink.resize(body.size, Image.Resampling.LANCZOS))
        # Remove detached fragments left by the old shoe and sleeve masks.
        data = np.array(body)
        components, _ = label(data[:, :, 3] > 95, structure=np.ones((3,3)))
        sizes = np.bincount(components.ravel())
        specks = (components > 0) & (sizes[components] < 35)
        data[binary_dilation(specks, iterations=2) & ((components == 0) | specks)] = 0
        body = Image.fromarray(data)
        # Draw from the hip behind the skirt to the rounded tip of each boot.
        feet = Image.new('RGBA', (body.width*3, (body.height+12)*3))
        draw = ImageDraw.Draw(feet)
        for hip, (toe, height), shade in ((10, right, '#302e35'), (-10, left, '#423d43')):
            for width, colour in ((21, '#100f16'), (13, shade)):
                # A contact foot stays on the ground while the hips dip.
                end = ((ax+toe)*3, (ay-height-11)*3)
                draw.line(((ax+hip)*3, (ay-56+bob)*3, *end), fill=colour, width=width*3)
                r = width*1.5
                draw.ellipse((end[0]-r, end[1]-r, end[0]+r, end[1]+r), fill=colour)
        legs = feet.resize((body.width, body.height+12), Image.Resampling.LANCZOS)
        upper, ux, uy = pose((body, ax, ay), 0, 0, 0, sway, -sway*.35)
        # Allow the crown and curl to travel beyond the original trim.
        canvas = Image.new('RGBA', (legs.width+48, legs.height+48))
        canvas.alpha_composite(legs, (24, 24))
        ax, ay = ax+24, ay+24
        canvas.alpha_composite(upper, (ax-ux, ay-uy+bob))
        box = canvas.getbbox()
        return canvas.crop(box), ax-box[0], ay-box[1]

    # Seven native loop frames. Mid-stride both heels leave the ground.
    for i, key in enumerate((
        ('run1', (-32, 0), (29, 10), 0, -3),
        ('run2', (-15, 0), (34, 19), 3, -6),
        ('run2', (  7, 0), ( 0, 20), 1, -2),
        ('run3', ( 30, 9), (-27, 5), -5, 5),
        ('run3', ( 34,17), (-23, 0), 1, 8),
        ('run4', (  5,18), (  4, 0), 3, 3),
        ('run1', (-28, 7), ( 30, 7), -5, -2),
    )):
        yield 'stride'+str(i), *step(*key)
    yield 'pivot', *pose('front', -3, 6, 3, -13, 10)
    yield 'turn_catch', *pose('idle', -4, 4, 3, -12, 9)
    yield 'stop_catch', *pose('run_brake', 5, 6, -5, 13, 7)
    yield 'stop_sway', *pose('run_settle', 2, 3, -3, -13, -5)

    # Both stock clips finish behind the shoulder. The second stroke goes
    # from a high, foreshortened blade to a nearly horizontal extension.
    cuts = {
        'slash_fold': swing(bodies['slash_return'], 6, 2, .04, 7, 0,
                            blade=(nail, grips['slash_return'], (71, -49))),
        'reverse_ready': pose(bodies['slash_return'], 4, 4, -4, -9, 3),
        'reverse_hit': swing(bodies['slash_return'], 14, 8, .10, 12, .04,
                             blade=(nail, grips['slash_return'], (85, -87))),
        'reverse_end': swing(bodies['slash_follow'], 10, 5, .10, 14, 0,
                             blade=(nail, grips['slash_follow'], (118, -14))),
    }
    for name, frame in cuts.items():
        yield name, *frame

    def airborne(base, kick, tuck):
        # Limit this adjustment to the legs. In particular the raised slash
        # has a low trailing nail that must stay straight.
        def source(x, y):
            legs = smooth((y+57)/48) * (1-smooth((abs(x)-43)/34))
            front = 1-smooth((x+20)/43)
            return x-kick*legs, y+legs*(5+tuck*front)
        return deform(base, source)

    for key, kick, tuck in (
        ('slash_ready', 8, 10), ('slash_follow', 13, 17), ('slash_fold', 7, 12),
        ('reverse_ready', 5, 13), ('reverse_hit', 9, 17), ('reverse_end', 12, 14),
        ('up_ready', 7, 11), ('up_follow', 12, 20), ('up_return', 5, 13),
    ):
        base = cuts[key] if key in cuts else poses[key]
        yield 'mid_'+key, *airborne(base, kick, tuck)

    yield 'dash_plant', *pose('dash_brake', 4, 4, -4, 14, 8)
    yield 'dash_rise', *pose('run_brake', -8, 7, 11, 19, 6)
    yield 'dash_step', *pose('run_push', -7, 3, 10, 16, 6, 5, 5)
    yield 'dash_drift', *pose('jump_lift', -12, 5, 18, 23, 12, 6, 11)

    yield 'hit_snap', *pose('hurt', 4, 8, 6, -14, 4)
    yield 'hit_arch', *pose('hurt', 11, -5, -12, -12, 12, 12, -7)
    yield 'hit_drop', *pose('hurt', -8, 9, 9, 12, 7, 9, 7)
    yield 'hit_brace', *pose('land', -9, 6, 7, 8, 6)
    yield 'weak_low', *pose('down', -10, 14, 9, -5, -2)
    yield 'weak_draw', *pose('down', -6, 8, 6, -2, 0)
    yield 'weak_high', *pose('down', -4, 4, 5, 2, 2)

    yield 'wall_open', *pose('jump_tuck', -5, 1, 5, 13, 5, 3, 12)

    # The map and arms travel together; alternate feet without bouncing the
    # whole renderer or swinging the map independently of the grip.
    for i, (left, right, bob, sway) in enumerate((
        ((-23,0), (21,3), 1,-2), ((-13,0), (18,10), 2,-3),
        ((  0,0), ( 0,13), 0,-1), (( 12,0), (-16,7), -2,2),
        (( 20,3), (-22,0), 1,3), (( 17,11), (-13,0), 2,2),
        ((  1,14), (  1,0), 0,0), ((-16,6), ( 12,0), -2,-2),
    )):
        yield 'map_step'+str(i), *step('map', left, right, bob, sway)

    for i, (tail, hem) in enumerate(((9, 4), (19, 9), (24, 15), (14, 12))):
        yield 'wind'+str(i), *pose('idle', -2, 1, 1, tail, hem)
    yield 'glance_up', *pose('idle', 8, -2, -1, -4, 0)
    yield 'gaze_up', *pose('up', -4, 1, 1, -3, 0)
    yield 'glance_down', *pose('idle', -6, 2, 3, 3, 0)
    yield 'gaze_down', *pose('down', -3, 3, 3, 4, 0)
    yield 'sit_lean', *pose('sit', -6, 4, 4, 5)
    yield 'sit_nod', *pose('sit', -12, 7, 9, 3)
    yield 'sit_sleep', *pose('sit', -19, 11, 12, -5)


def accessory_follow(packed, deform):
    # Local offsets in sprite pixels. Sample each landmark on the already
    # posed art, since the collar moves substantially during a landing.
    beats = {
        'stride0': (2, -1), 'stride1': (3, 2), 'stride2': (1, 3),
        'stride3': (-2, 1), 'stride4': (-3, -2), 'stride5': (-1, 1), 'stride6': (1, 2),
        'stop_catch': (4, -2), 'stop_sway': (-4, 1), 'run_settle': (-2, 1),
        'jump_push': (3, 3), 'jump_collect': (2, 3), 'jump_tuck': (1, 2),
        'jump_lift': (0, 1), 'jump_float': (-1, 0), 'jump_apex': (-2, -1),
        'fall_tip': (-2, -2), 'fall_release': (-1, -3), 'fall_sweep': (1, -3),
        'air_fall': (2, -3), 'fall_flutter': (1, -2), 'fall_flare': (2, -3),
        'wing_gather': (2, -3), 'wing_tuck': (3, 1), 'wing_kick': (3, 4),
        'wing_extend': (1, 3), 'wing_float': (-1, 2), 'wing_settle': (-2, 1),
        'wing_release': (-1, 0), 'wing_return': (1, -2),
        'touch': (1, -3), 'impact': (2, -3), 'crumple': (1, 3),
        'impact_hold': (-1, 2), 'stand_up': (1, -1), 'cushion': (-2, 2),
        'pivot': (-3, 1), 'turn_catch': (3, 1), 'dash_rise': (4, -1),
    }
    result = []
    for name, image, ax, ay in packed:
        if name not in beats:
            result.append((name, image, ax, ay))
            continue
        r, g, b, alpha = np.asarray(image, dtype=np.int16).transpose(2, 0, 1)
        y, x = np.ogrid[:image.height, :image.width]
        opaque = alpha > 185
        fruit = opaque & (r-g > 42) & (r-b > 32) & (x > ax) & (y < ay-89)
        charm = opaque & (g-r > 21) & (g-b > 8) & (y > ay-99) & (abs(x-ax) < 44)
        marks = []
        for mask, radius, weight in ((fruit, 29, .62), (charm, 32, 1)):
            py, px = np.nonzero(mask)
            if len(px) > 16:
                marks.append((float(np.median(px))-ax, float(np.median(py))-ay, radius, weight))
        # The short grip stays close to the shoulder, unlike the loose charm.
        if name.startswith(('jump_', 'stride', 'fall_')):
            marks.append((34, -91, 23, .35))
        dx, dy = beats[name]

        def sample(u, v):
            follow = sum(weight * (1-smooth((((u-cx)**2+(v-cy)**2)**.5/radius-.38)/.62))
                         for cx, cy, radius, weight in marks)
            return u-dx*follow, v-dy*follow

        result.append((name, *deform((image, ax, ay), sample)))
    return result

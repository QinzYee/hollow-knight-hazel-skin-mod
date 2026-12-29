"""Paint scene stand-ins at their native texture coordinates."""

import argparse
import json
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pack_art import ROOT
from pack_superdash import into_atlas, rgba
from pack_v5 import shadow_quake


SOURCE = ROOT / 'art' / 'ability-acquisition-uv.json'
ARRIVAL_SOURCE = ROOT / 'art' / 'dream-arrival-uv.json'
ATLASES = {
    'shriek': ('HazelGetShriek.png', 512),
    'cloak': ('HazelGetCloak.png', 1024),
    'dream_nail': ('HazelGetDreamNail.png', 1024),
    'arrival': ('HazelDreamArrival.png', 1024),
}


def load_poses(output):
    names = {'idle', 'sit', 'up', 'down', 'front', 'air_fall', 'pickup_float', 'pickup_fold', 'pickup_open',
             'pickup_drift', 'pickup_hold', 'pickup_bend', 'pickup_ready',
             'pickup_low', 'pickup_pause', 'pickup_lean', 'pickup_recoil', 'pickup_lower', 'pickup_nod'}
    atlas = rgba(output / 'Hazel.png')
    poses = {}
    for row in (output / 'Hazel.tsv').read_text(encoding='ascii').splitlines():
        name, *fields = row.split('	')
        if name in names:
            x, y, w, h, ax, ay = map(int, fields)
            poses[name] = atlas.crop((x, y, x+w, y+h)), ax, ay
    return poses


def submerged_head(pose):
    image, ax, ay = pose
    mask = Image.new('L', image.size)
    ImageDraw.Draw(mask).polygon([(0, 0), (image.width, 0), (image.width, ay-67),
                                 (ax+56, ay-67), (ax+38, ay-111), (ax+30, ay-117),
                                 (ax-42, ay-117), (0, ay-124)], fill=255)
    head = Image.composite(image, Image.new('RGBA', image.size), mask)
    # In the well the head sits at the surface. Braid below that line is
    # submerged with the collar rather than holding the whole head above it.
    head = head.crop((0, 0, head.width, ay-116))
    return head.crop(head.getbbox())


def insert(canvas, dest, pose, shade=0, dx=0, scale=.44, flatten=1):
    if shade:
        pose = shadow_quake(pose, shade)
    image, ax, ay = pose
    scale = min(scale, (canvas.width-3)/image.width, (canvas.height-2)/image.height)
    width, height = max(1, round(image.width*scale)), max(1, round(image.height*scale*flatten))
    sprite = image.resize((width, height), Image.Resampling.LANCZOS)
    left, _, right, _ = dest['worldBounds']
    origin = (dx-left)*canvas.width/(right-left)
    x = max(1, min(canvas.width-width-1, round(origin-ax*scale)))
    y = max(1, min(canvas.height-height, canvas.height-1-round(ay*scale*flatten)))
    canvas.alpha_composite(sprite, (x, y))


def void_orb(canvas, beat):
    layer = Image.new('RGBA', (canvas.width*3, canvas.height*3))
    draw = ImageDraw.Draw(layer)
    w, h = layer.size
    phase = beat*pi*.36
    cx, cy = w*.50, h*.51
    radius = min(w, h)*(.32+.018*sin(phase))
    draw.ellipse((cx-radius, cy-radius*.96, cx+radius, cy+radius*.96), fill='#090913',
                 outline='#24203a', width=max(1, round(radius*.10)))
    for turn in range(3):
        angle = phase+2*pi/3*turn
        x, y = cx+cos(angle)*radius*.65, cy+sin(angle)*radius*.69
        r = radius*(.27+.055*cos(phase+turn))
        draw.ellipse((x-r, y-r, x+r, y+r), fill='#0c0b19')
    draw.arc((cx-radius*.80, cy-radius*.80, cx+radius*.80, cy+radius*.80),
             round(phase*65), round(phase*65)+51, fill='#78ae9e', width=max(1, round(radius*.061)))
    canvas.alpha_composite(layer.resize(canvas.size, Image.Resampling.LANCZOS))


def void_wisps(canvas, beat, strength):
    w, h = canvas.size
    layer = Image.new('RGBA', (w*3, h*3))
    draw = ImageDraw.Draw(layer)
    for side, drift in ((-1, .13), (1, .21), (1, .33)):
        points = []
        for step in range(17):
            t = step/16
            wave = sin(t*pi + beat*.52) * sin(t*pi) * .10
            x = .49 + side*(.075 + drift*t + wave)
            y = .88 - t*(.42 + drift*.49) + cos(t*pi*2+beat*.24)*.045
            thick = (1-t) * (.036 + drift*.09)
            points.append((x*w*3, y*h*3, thick*w*3))
        draw.polygon([(x-r,y) for x,y,r in points]+[(x+r,y) for x,y,r in reversed(points)],
                     fill=(10, 9, 21, round(216*strength)))
        draw.line([(x+r*.24,y) for x,y,r in points[4:12]], fill=(98, 173, 156, round(115*strength)),
                  width=2, joint='curve')
    canvas.alpha_composite(layer.resize(canvas.size, Image.Resampling.LANCZOS))


def paint_shriek(info, poses, step):
    canvas = Image.new('RGBA', tuple(info['pixelSize']))
    if 4 <= step < 9:
        void_orb(canvas, step)
    elif step < 4:
        key = 'pickup_float' if step < 2 else 'pickup_fold'
        insert(canvas, info, poses[key], (0, .55, .93, .97)[step], dx=-.06,
               scale=(.414, .414, .39, .35)[step], flatten=.78 if step == 3 else 1)
    else:
        if step == 9:
            void_wisps(canvas, step, .72)
        key = 'pickup_open' if step % 2 else 'pickup_drift'
        insert(canvas, info, poses[key], .61 if step == 17 else .97, scale=.43)
    return canvas


def paint_cloak(info, poses, head, step):
    canvas = Image.new('RGBA', tuple(info['pixelSize']))
    if step < 3:
        insert(canvas, info, poses['air_fall' if step == 0 else 'pickup_float'], scale=.43)
    elif step <= 21:
        # The mask stays at the surface as a wave of ink climbs over it.
        base = head.copy()
        if step >= 11:
            strength = min(1, (step-10)/10)
            dark = shadow_quake((head, 0, 0), .96 if step >= 19 else .86)[0]
            pixels = np.array(dark)
            if step < 19:
                pixels[:, :, :3] = np.rint(pixels[:, :, :3] * .39)
            dark = Image.fromarray(pixels)
            cover = Image.new('L', head.size)
            boundary = head.height*(1-strength)
            ImageDraw.Draw(cover).polygon([(0, head.height), (0, boundary+3),
                                           (head.width*.26, boundary-2),
                                           (head.width*.57, boundary+3),
                                           (head.width, boundary-1), (head.width, head.height)], fill=255)
            base = Image.composite(dark, head, cover.filter(ImageFilter.GaussianBlur(.75)))
        if step == 21:
            void_wisps(canvas, step, .6)
        drift = (-.055 if step == 9 else .055 if step == 10 else 0)
        insert(canvas, info, (base, base.width//2, base.height-1), dx=drift, scale=.47)
    elif step <= 32:
        if step <= 30:
            void_wisps(canvas, step, max(.27, 1-abs(26-step)*.14))
        key = 'pickup_open' if step <= 25 else 'pickup_fold' if step < 30 else 'pickup_hold'
        insert(canvas, info, poses[key], .97 if step < 30 else .62 if step == 30 else 0, scale=.43)
    else:
        key = ('pickup_hold', 'pickup_bend', 'pickup_ready', 'idle', 'idle')[step-33]
        insert(canvas, info, poses[key], scale=.43)
    return canvas


def dream_flash(body, strength, rays):
    # A white silhouette comes into focus inside a pale, warm veil.
    mask = body.getchannel('A')
    light = Image.new('RGBA', body.size, (255, 247, 252))
    light.putalpha(mask)
    halo = Image.new('RGBA', body.size, (250, 211, 237))
    radius = 6 + 8*strength
    coverage = np.asarray(mask.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) * strength * .82
    y, x = np.ogrid[:body.height, :body.width]
    if rays:
        left, top, right, bottom = mask.getbbox()
        dx, dy = x - (left+right)*.5, y - (top+bottom)*.47
        size = min(body.size)
        for angle, length, width, weight in (
            (-2.82, .36, .045, .33), (-1.91, .35, .073, .48),
            (-.21, .41, .036, .38), (.77, .39, .041, .49), (2.02, .33, .061, .39),
        ):
            along = (dx*cos(angle) + dy*sin(angle)) / size
            across = (dy*cos(angle) - dx*sin(angle)) / size
            plume = np.exp(-((along-length*.63)/(length*.47))**2 - (across/width)**2)
            coverage += plume * 105*strength*weight
    # Feather the air light before the packed cell ends so the flash can
    # contract onto the narrow third drawing without revealing a rectangle.
    edge = np.minimum(np.minimum(x,body.width-1-x),np.minimum(y,body.height-1-y))
    halo.putalpha(Image.fromarray(np.rint(np.clip(coverage, 0, 255) * np.clip(edge/9, 0, 1)).astype(np.uint8)))
    halo.alpha_composite(Image.blend(body, light, strength))
    return halo


def paint_arrival(info, poses, step):
    # The sprite library reuses two falling tiles and the long landing hold.
    # Match that timing using the existing front and ordinary pickup artwork.
    key = (
        'pickup_open', 'pickup_open', 'pickup_drift',
        'pickup_open', 'pickup_drift', 'pickup_fold', 'pickup_open', 'pickup_drift', 'pickup_fold',
        'pickup_low', 'pickup_pause', 'pickup_pause', 'pickup_recoil',
        'pickup_lean', 'pickup_lower', 'pickup_nod', 'idle',
    )[step-2]
    sprite, ax, ay = poses[key]
    canvas = Image.new('RGBA', tuple(info['pixelSize']))
    left, bottom, right, top = info['worldBounds']
    density_x, density_y = canvas.width/(right-left), canvas.height/(top-bottom)
    # Respect the native trimmed tile without cutting the curl or the horns.
    scale_x = min(density_x/132, (canvas.width-2)/sprite.width)
    scale_y = min(density_y/132, (canvas.height-2)/sprite.height)
    resized = sprite.resize((round(sprite.width*scale_x), round(sprite.height*scale_y)),
                            Image.Resampling.LANCZOS)
    x = round(-left*density_x - ax*scale_x)
    # The first two character drawings share a large tile with the flash.
    # Later tiles already move down with the actor, so use their bottom edge.
    floor = -.609375 if step < 4 else bottom if step < 11 else -1.40625
    y = round((top-floor)*density_y - ay*scale_y)
    x = max(1, min(x, canvas.width-resized.width-1))
    y = max(1, min(y, canvas.height-resized.height-1))
    canvas.alpha_composite(resized, (x, y))
    return dream_flash(canvas, (.99, .71, .29)[step-2], step < 4) if step < 5 else canvas


def paint_dream_nail(info, poses, step):
    # DN Get 1 holds the bowed pose. DN Get 2 and 3 lift the orb into a blade.
    key = ('idle', 'down', 'sit', 'sit', 'down')[step] if step < 5 else 'up'
    body, ax, ay = poses[key]
    canvas = Image.new('RGBA', tuple(info['pixelSize']))
    left, bottom, _, top = info['worldBounds']
    sx = min(64/132, (canvas.width-2)/body.width)
    sy = min(64/132, (canvas.height-2)/body.height)
    w, h = round(body.width*sx), round(body.height*sy)
    # Lean back to keep the raised orb clear of the mask in the narrow tiles.
    lean = 10 if step >= 5 else 0
    x = max(1, min(canvas.width-w-1, round(-left*64-ax*sx) + lean))
    y = max(1, min(canvas.height-h, round((top+1.39)*64-ay*sy)))
    canvas.alpha_composite(body.resize((w, h), Image.Resampling.LANCZOS), (x, y))
    if step < 4:
        return canvas
    cx = max(10, round(-left*64) - (12 if step == 4 else 27))
    cy = round((top + (.68 if step == 4 else .32))*64)
    if step >= 5:
        hand = ImageDraw.Draw(canvas)
        grip = [(round(-left*64)-2, cy+19), (cx+7, cy+12), (cx, cy+3)]
        hand.line(grip, fill='#121120', width=8, joint='curve')
        hand.line(grip, fill='#33394e', width=4, joint='curve')
    if step < 10:
        orb = Image.new('RGBA', (19, 19))
        void_orb(orb, step)
        canvas.alpha_composite(orb, (cx-9, cy-9))
        return canvas
    light = Image.new('RGBA', canvas.size)
    draw = ImageDraw.Draw(light)
    length = (12, 48, 74, 80, 81, 81, 81, 81)[step-10]
    draw.polygon([(cx-5, cy), (cx, max(2, cy-length)), (cx+5, cy)], fill='#fff9ff')
    draw.ellipse((cx-9, cy-9, cx+9, cy+9), fill='#fff4f4')
    if step < 13:
        draw.line((6, cy, canvas.width-7, cy), fill=(255, 237, 245, 160), width=2)
        canvas = dream_flash(canvas, (.74, .38, .12)[step-10], True)
    for radius in (8, 3):
        canvas.alpha_composite(light.filter(ImageFilter.GaussianBlur(radius)))
    canvas.alpha_composite(light)
    return canvas


def painted_frames(output):
    poses = load_poses(output)
    registry = Path(__file__).with_name('dream-nail-get-uv.json')
    for step, info in enumerate(json.loads(registry.read_text(encoding='utf-8'))):
        yield 'dream_nail', info, paint_dream_nail(info, poses, step)
    head = submerged_head(poses['front'])
    registry = json.loads(SOURCE.read_text(encoding='utf-8'))
    for group, rows in registry.items():
        for info in rows:
            step = int(info['sprite'][-3:])
            paint = paint_shriek(info, poses, step) if group == 'shriek' else paint_cloak(info, poses, head, step)
            yield group, info, paint
    for info in json.loads(ARRIVAL_SOURCE.read_text(encoding='utf-8')):
        yield 'arrival', info, paint_arrival(info, poses, int(info['sprite'][-4:]))


def pack(output):
    atlases = {name: Image.new('RGBA', (size, size)) for name, (_, size) in ATLASES.items()}
    occupied = {name: Image.new('1', atlas.size) for name, atlas in atlases.items()}
    written = set()
    for group, info, paint in painted_frames(output):
        rect = tuple(info['atlasRect'])
        x0, y0, x1, y1 = rect
        tile = into_atlas(paint, info['uvCornerOrder'])
        atlas = atlases[group]
        if (group, rect) in written and atlas.crop(rect).tobytes() == tile.tobytes():
            continue
        if (tile.size != (x1-x0, y1-y0) or not tile.getchannel('A').getbbox() or
                not (0 <= x0 < x1 <= atlas.width and 0 <= y0 < y1 <= atlas.height) or
                occupied[group].crop(rect).getbbox()):
            raise ValueError('Invalid scene stand-in tile: ' + info['sprite'])
        atlas.paste(tile, (x0, y0))
        occupied[group].paste(1, rect)
        written.add((group, rect))
    for group, (filename, _) in ATLASES.items():
        atlases[group].save(output / filename, optimize=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    pack(parser.parse_args().output)

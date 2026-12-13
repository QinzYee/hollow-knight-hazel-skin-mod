"""Pack Howling Wraiths and Abyss Shriek effects into their native UV layouts."""

import argparse
import json
from math import floor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import map_coordinates

from pack_art import ROOT
from paint_shriek import shriek_base, shriek_wave
from pack_superdash import into_atlas, opacity, rgba
from pack_v4 import smooth


SOURCE = ROOT / 'art' / 'original-vfx'
ATLAS_SIZE = (2048, 2048)
PREVIEW_NAME = 'Hazel-0.5.17-scream'

# Track only the crest of the foreground wraith while its head is visible.
# Each key stores its center in tenths of the native frame and its opacity.
CHERRY_KEYS = {
    2: (4.55, 3.16, .28),
    3: (4.94, 2.81, .74),
    4: (4.88, 2.84, .80),
    5: (4.82, 2.77, .80),
    6: (4.75, 2.90, .71),
    7: (4.74, 3.02, .29),
}
# Centers and visibility of the foreground wraith's own eye sockets.
WAIL_EYES = {
    2: (3.36, 4.53, 5.99, 4.56, .40),
    3: (3.53, 4.12, 6.37, 4.16, .88),
    4: (3.47, 4.26, 6.22, 4.28, 1),
    5: (3.49, 4.16, 6.14, 4.18, 1),
    6: (3.27, 4.05, 6.32, 4.15, .89),
    7: (3.43, 4.25, 6.02, 4.37, .36),
}
GEL_STRENGTH = (0, .23, .70, .92, 1, .98, .93, .68, .32, .20, .13, .06, 0)
GEL_STOPS = (0, .10, .24, .42, .62, .78, .91, 1)
GEL_COLORS = (
    (0, 0, 0), (14, 23, 30), (30, 47, 43), (49, 72, 64),
    (76, 115, 99), (112, 160, 141), (154, 192, 174), (221, 245, 229),
)


def cherry_mark():
    mark = Image.new('RGBA', (84, 84))
    draw = ImageDraw.Draw(mark)
    draw.line(((45, 40), (54, 22), (66, 18)), fill=(167, 231, 173, 230), width=6)
    draw.ellipse((21, 33, 62, 72), fill=(159, 73, 100, 232))
    draw.ellipse((25, 34, 59, 66), fill=(206, 104, 125, 238))
    draw.ellipse((30, 39, 42, 48), fill=(251, 186, 172, 224))
    return mark.filter(ImageFilter.GaussianBlur(2.5))


def mint_flash(original):
    pixels = np.array(original)
    light = pixels[..., :3].max(axis=2).astype(np.float32) / 255
    # Keep the flare transparent across its dark core so Hazel reads through it.
    bright = np.clip((light - .07) / .93, 0, 1)
    pixels[..., 3] = np.rint(pixels[..., 3] * bright ** .68)
    pixels[..., :3] = np.rint(np.array([69, 117, 99]) +
                             np.array([160, 134, 139]) * bright[..., None] ** 1.7)
    return Image.fromarray(pixels)


def wail_sockets(rgb, key):
    left_x, left_y, right_x, right_y, strength = key
    height, width = rgb.shape[:2]
    y, x = np.mgrid[:height, :width].astype(np.float32)
    shift = np.zeros((height, width), dtype=np.float32)
    for side, cx, cy in ((-1, left_x, left_y), (1, right_x, right_y)):
        across = (x-cx*width/10) / (.055*width)
        down = (y-cy*height/10) / (.096*height)
        falloff = np.exp(-.77*across**2 - .95*down**2)
        # Lower the outside of each existing socket, with the inner edge raised
        # toward the bridge. The remap fades before reaching the native streaks.
        shift += np.tanh(side*across*2.4) * falloff * (width*.033*strength)
    return np.stack([map_coordinates(rgb[..., channel], (y-shift, x), order=1, mode='nearest')
                     for channel in range(3)], axis=2)


def jelly_wave(original, index, cherry):
    pixels = np.array(original)
    rgb = pixels[..., :3].astype(np.float32) / 255
    if index in WAIL_EYES:
        rgb = wail_sockets(rgb, WAIL_EYES[index])
    light = .69*rgb[..., 0] + .24*rgb[..., 1] + .07*rgb[..., 2]
    tint = np.clip((light-.055)/.46, 0, 1)[..., None]
    mint = rgb * (1-tint) + light[..., None] * np.array((.92, 1.02, .96)) * tint

    # The sharp native streaks supply the wet highlights. The interior of each
    # long spirit falls from translucent mint into deep green and ink.
    reference = Image.fromarray(np.rint(light*255).astype(np.uint8))
    diffuse = np.asarray(reference.filter(ImageFilter.GaussianBlur(2.5))) / 255
    y, x = np.ogrid[:original.height, :original.width]
    incidence = .035*(1-x/original.width) - .061*y/original.height
    gleam = np.maximum(light-diffuse, 0) * np.clip((light-.35)/.5, 0, 1) * .55
    tone = np.clip(light + incidence*light + gleam, 0, 1)
    gel = np.stack([np.interp(tone, GEL_STOPS, values) for values in zip(*GEL_COLORS)], axis=2)
    strength = GEL_STRENGTH[index] * np.clip(light/.34+.19, 0, 1)[..., None]
    pixels[..., :3] = np.rint(np.clip(mint*255*(1-strength) + gel*strength, 0, 255))
    canvas = Image.fromarray(pixels)
    if index in CHERRY_KEYS:
        x, y, strength = CHERRY_KEYS[index]
        size = round(original.width * .068)
        mark = opacity(cherry.resize((size, size), Image.Resampling.LANCZOS), strength)
        canvas.alpha_composite(mark, (round(x*original.width/10-size/2),
                                      round(y*original.height/10-size/2)))
    canvas.putalpha(original.getchannel('A'))
    return canvas


def load_clips():
    data = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    group = next(group for group in data['groups'] if group['id'] == 'scream')
    cherry = cherry_mark()
    clips = {}
    for row in group['rows']:
        for clip in row['clips']:
            name = clip['name']
            frames = []
            for i, info in enumerate(clip['frames']):
                original = rgba(SOURCE / info['file'])
                painted = None
                if name == 'Scream1':
                    painted = jelly_wave(original, i, cherry)
                elif name == 'Scream1 Base':
                    painted = mint_flash(original)
                elif name == 'Scream2':
                    painted = shriek_wave(original, info, i)
                elif name == 'Scream2 Base':
                    painted = shriek_base(original)
                frames.append((info, original, painted))
            clips[name] = (clip['fps'], frames)
    return clips


def pack_atlas(output, clips, names, source_id, filename):
    atlas = Image.new('RGBA', ATLAS_SIZE)
    occupied = Image.new('1', ATLAS_SIZE)
    for name in names:
        for info, _, painted in clips[name][1]:
            painted = into_atlas(painted, info['uvCornerOrder'])
            x0, y0, x1, y1 = rect = tuple(info['atlasRect'])
            if (info['texturePathID'] != source_id or painted.size != (x1-x0, y1-y0) or
                    not (0 <= x0 < x1 <= atlas.width and 0 <= y0 < y1 <= atlas.height) or
                    occupied.crop(rect).getbbox()):
                raise ValueError('Invalid scream tile: ' + info['sprite'])
            atlas.paste(painted, (x0, y0))
            occupied.paste(1, rect)
    output.mkdir(parents=True, exist_ok=True)
    atlas.save(output / filename, optimize=True)


def pack(output, clips):
    pack_atlas(output, clips, ('Scream1', 'Scream1 Base'), 327, 'GreenJellyScream.png')
    pack_atlas(output, clips, ('Scream2', 'Scream2 Base'), 400, 'HazelShriek.png')


def preview(output, payload, clips):
    poses = {}
    pose_atlas = rgba(payload / 'Hazel.png')
    for line in (payload / 'Hazel.tsv').read_text(encoding='ascii').splitlines():
        name, *fields = line.split('\t')
        x, y, w, h, ax, ay = map(int, fields)
        poses[name] = (pose_atlas.crop((x, y, x+w, y+h)), ax, ay)

    title = ImageFont.truetype('msyh.ttc', 25)
    label = ImageFont.truetype('msyh.ttc', 15)
    background = Image.new('RGBA', (612, 400), '#171e25')
    draw = ImageDraw.Draw(background)
    draw.text((18, 14), '普通上吼 · 逐帧重绘', font=title, fill='#e9f5e9')
    draw.text((20, 49), '离线合成', font=label, fill='#9eb9ac')
    draw.rounded_rectangle((16, 77, 394, 366), radius=8, fill='#24343c')
    draw.rounded_rectangle((406, 77, 596, 366), radius=8, fill='#24343c')
    draw.text((420, 92), '动作放大', font=label, fill='#d1e7d7')
    scale, ox, oy = 31, 205, 302
    draw.line((26, 345, 384, 345), fill='#526b70', width=1)

    def effect(canvas, name, seconds, effect_scale, offset_y):
        fps, frames = clips[name]
        index = floor(seconds * fps + 1e-6)
        if not 0 <= index < len(frames):
            return
        info, _, art = frames[index]
        x0, y0, x1, y1 = info['worldBounds']
        sx, sy = effect_scale
        canvas.alpha_composite(art.resize((max(1, round((x1-x0)*sx*scale)),
                                           max(1, round((y1-y0)*sy*scale))), Image.Resampling.LANCZOS),
                               (round(ox+x0*sx*scale), round(oy-(offset_y+y1*sy)*scale)))

    def compose(seconds):
        canvas = background.copy()
        cast = ('scream_open', 'scream_hold1', 'scream_hold2', 'scream_hold3',
                'scream_hold1', 'scream_hold2', 'scream_hold3')
        shake = (0, .018, -.013, .012, -.016, .016, -.009)
        step = floor(seconds * clips['Scream'][0] + 1e-6)
        jitter = 0
        if step < 0:
            pose = 'scream_air' if step < -1 else 'scream_open'
            caption = '施法准备'
        elif step < len(cast):
            pose, jitter = cast[step], shake[step]
            caption = ('收紧起势', '正面爆发')[step] if step < 2 else '吼波展开'
        elif seconds < .40:
            pose, caption = 'scream_release', '收势'
        elif seconds < .445:
            pose, caption = 'scream_air', '接回空中姿势'
        else:
            pose, caption = 'air_fall', '接回空中姿势'
        # Prefab Transform scale times the tk2d sprite's own scale.
        effect(canvas, 'Scream1', seconds, (1.4*1.29, 1.4*1.51), 2.59)
        image, ax, ay = poses[pose]
        units = scale / 132
        descent = smooth((seconds-.445) / .23) * .80
        canvas.alpha_composite(image.resize((round(image.width*units), round(image.height*units)),
                                            Image.Resampling.LANCZOS),
                               (round(ox + jitter*scale - ax*units),
                                round(oy+(1.375+descent-abs(jitter)*.78)*scale-ay*units)))
        effect(canvas, 'Scream1 Base', seconds, (1.6*1.2, 1.6*1.11), -.01)
        zoom = .80
        canvas.alpha_composite(image.resize((round(image.width*zoom), round(image.height*zoom)),
                                            Image.Resampling.LANCZOS),
                               (round(499 - ax*zoom + jitter*scale*3),
                                round(329 - ay*zoom - abs(jitter)*scale*2)))
        ImageDraw.Draw(canvas).text((20, 372), caption, font=label, fill='#d1e7d7')
        return canvas.convert('RGB')

    output.mkdir(parents=True, exist_ok=True)
    frames = [compose(i / 100) for i in range(-10, 72, 2)]
    frames[0].save(output / (PREVIEW_NAME + '.gif'), save_all=True,
                   append_images=frames[1:], duration=[20]*(len(frames)-1)+[420], loop=0, disposal=2)
    still = Image.new('RGB', (1244, 776), '#171e25')
    draw = ImageDraw.Draw(still)
    draw.text((20, 16), '普通上吼 · 主吼波逐帧对照', font=title, fill='#e9f5e9')
    draw.text((338, 23), '离线合成', font=label, fill='#9eb9ac')
    for i, (info, original, painted) in enumerate(clips['Scream1'][1]):
        left = 67 + i%7*166
        top = 68 + i//7*266
        draw.text((left+6, top-20), f'{i+1:02}', font=label, fill='#9eb9ac')
        x0, y0, x1, y1 = info['worldBounds']
        px_per_unit = 23
        dimensions = (max(1, round((x1-x0)*px_per_unit)), max(1, round((y1-y0)*px_per_unit)))
        for j, art in enumerate((original, painted)):
            y = top+j*119
            if i%7 == 0:
                draw.text((20, y+44), ('原作', '重绘')[j], font=label, fill='#d1e7d7')
            draw.rounded_rectangle((left, y, left+157, y+114), radius=6, fill='#24343c')
            art = art.resize(dimensions, Image.Resampling.LANCZOS)
            still.paste(art, (round(left+78+x0*px_per_unit), round(y+59-y1*px_per_unit)), art)

    draw.text((20, 590), '施法与收势', font=label, fill='#d1e7d7')
    _, stock_poses = clips['Scream']
    _, stock, _ = stock_poses[1]
    draw.rounded_rectangle((20, 614, 164, 761), radius=7, fill='#24343c')
    still.paste(stock, (92-stock.width//2, 734-stock.height), stock)
    draw.text((32, 740), '原作施法', font=label, fill='#d1e7d7')
    for i, (pose, caption) in enumerate((
        ('scream_open', '收紧起势'), ('scream_hold1', '正面爆发'),
        ('scream_hold2', '衣发回摆'), ('scream_hold3', '爆气维持'),
        ('scream_release', '转肩收势'), ('scream_air', '接入跳姿'), ('air_fall', '正常空中'),
    )):
        left = 174 + i*151
        draw.rounded_rectangle((left, 614, left+144, 761), radius=7, fill='#24343c')
        art, ax, ay = poses[pose]
        art = art.resize((round(art.width*.5), round(art.height*.5)), Image.Resampling.LANCZOS)
        still.paste(art, (left+72-round(ax*.5), 738-round(ay*.5)), art)
        draw.text((left+12, 740), caption, font=label, fill='#d1e7d7')
    still.save(output / (PREVIEW_NAME + '.png'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    changes = load_clips()
    pack(args.output, changes)
    if args.preview:
        preview(args.preview, args.output, changes)

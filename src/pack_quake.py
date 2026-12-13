"""Paint the player dive effects at their existing tk2d texture coordinates."""

import argparse
import json
from math import pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from pack_art import ROOT
from pack_superdash import into_atlas, jellies, opacity, rgba
from paint_shadow_dash import sharp_impact, strand_matte


SOURCE = ROOT / 'art' / 'original-vfx'
SHADOW_SLAM = 'Quake Blast 2'
SHADOW_CHARGE = 'Quake Charge 2'
ATLASES = {235: 'GreenJellyQuake.png', 400: 'GreenJellyQuakeNeutral.png',
           SHADOW_SLAM: 'GreenJellyQuakeShadow.png'}
MINT_CLIPS = {'Quake Charge', 'Quake Dash', 'Quake Blast', 'Quake 1 Pillar'}
SHADOW_CLIPS = {'Quake 2 Trail', 'Quake 2 Blast', 'Quake 2 Pillar', 'Quake 2 Mega'}
JELLY_HOPS = (
    (-.51, .40, .48, .00, .72),
    (-.60, .42, .67, .04, .94),
    (-.72, .36, .99, .17, .94),
    (-.85, .32, .89, .19, .68),
    (-.97, .29, .62, .07, .29),
)
FLAME_GROWTH = (.24, .41, .72, .94, 1., .83, .53, 0, 0, 0)
INK_GREEN = ((103, 155, 121), (55, 106, 80))

# Follow a few existing ribbons through the burst. Widths are fractions
# of the shorter tile side, including for the very narrow pillar frames.
SHADOW_STRANDS = {
    'Quake 2 Trail': (
        ((.12, (.63,.30), ((.70,.52),(.78,.72),(.57,.88))),
         (.09, (.24,.24), ((.18,.51),(.23,.74),(.45,.93)))),
        ((.13, (.57,.31), ((.53,.52),(.75,.76),(.52,.91))),
         (.10, (.33,.34), ((.22,.61),(.20,.77),(.46,.92)))),
        ((.12, (.59,.32), ((.70,.51),(.81,.74),(.55,.87))),
         (.10, (.34,.28), ((.29,.54),(.22,.74),(.44,.91)))),
    ),
    'Quake 2 Blast': (
        ((.17, (.55,.90), ((.60,.82),(.56,.55),(.62,.36))),
         (.15, (.23,.86), ((.18,.70),(.14,.46),(.10,.24)))),
        ((.16, (.52,.89), ((.45,.76),(.46,.52),(.49,.52)), ((.57,.47),(.52,.70),(.51,.78))),
         (.18, (.63,.88), ((.68,.77),(.71,.53),(.71,.44)))),
        ((.14, (.57,.83), ((.65,.64),(.69,.45),(.72,.21)), ((.78,-.06),(.78,.38),(.72,.65))),
         (.15, (.27,.86), ((.17,.80),(.10,.60),(.07,.38)))),
        ((.15, (.58,.83), ((.65,.62),(.69,.40),(.73,.19)), ((.82,-.07),(.80,.34),(.74,.65))),
         (.15, (.31,.90), ((.25,.68),(.13,.39),(.09,.23)))),
        ((.17, (.57,.74), ((.64,.52),(.70,.34),(.74,.13))),
         (.14, (.30,.91), ((.24,.73),(.21,.56),(.17,.34)))),
        ((.23, (.60,.77), ((.62,.70),(.63,.61),(.64,.52))),),
    ),
    'Quake 2 Pillar': (
        ((.27, (.10,.25), ((.30,.31),(.49,.29),(.67,.31)), ((.82,.34),(.67,.43),(.50,.44))),
         (.23, (.34,.77), ((.51,.82),(.72,.81),(.88,.71)))),
        ((.27, (.18,.20), ((.40,.27),(.61,.30),(.75,.29)), ((.88,.34),(.67,.45),(.49,.46))),
         (.25, (.38,.74), ((.58,.78),(.71,.84),(.85,.86)))),
        ((.28, (.26,.26), ((.25,.39),(.43,.50),(.65,.50)), ((.96,.52),(.91,.69),(.67,.75))),
         (.24, (.47,.70), ((.57,.72),(.62,.76),(.68,.86)))),
        ((.29, (.20,.31), ((.38,.51),(.56,.48),(.72,.35))),
         (.25, (.58,.57), ((.77,.59),(.96,.65),(.83,.72)))),
        ((.28, (.45,.45), ((.56,.52),(.67,.56),(.68,.62))),),
        ((.30, (.05,.37), ((.18,.29),(.31,.22),(.48,.15))),),
    ),
    'Quake 2 Mega': (
        ((.13, (.23,.88), ((.21,.86),(.18,.75),(.16,.69))),
         (.10, (.66,.95), ((.76,.89),(.82,.83),(.85,.76)))),
        ((.11, (.69,.91), ((.76,.77),(.83,.62),(.88,.39))),
         (.09, (.27,.89), ((.22,.85),(.15,.70),(.13,.59)))),
        ((.095, (.68,.93), ((.73,.79),(.67,.66),(.62,.48))),
         (.08, (.16,.93), ((.13,.84),(.11,.68),(.09,.59)))),
        ((.09, (.67,.90), ((.70,.68),(.64,.51),(.54,.29))),
         (.07, (.17,.87), ((.15,.76),(.14,.65),(.16,.48)))),
        ((.085, (.74,.89), ((.77,.71),(.74,.58),(.64,.36))),
         (.07, (.20,.86), ((.18,.72),(.20,.55),(.28,.40)))),
        ((.084, (.71,.84), ((.75,.65),(.71,.52),(.65,.32))),
         (.065, (.23,.83), ((.21,.69),(.25,.52),(.33,.31)))),
        ((.083, (.68,.80), ((.69,.62),(.67,.48),(.63,.31))),
         (.062, (.20,.80), ((.18,.69),(.22,.47),(.29,.33)))),
        ((.079, (.55,.56), ((.61,.44),(.60,.35),(.57,.24))),
         (.068, (.26,.81), ((.29,.69),(.32,.60),(.35,.52)))),
        ((.087, (.69,.48), ((.65,.43),(.64,.38),(.63,.34))),),
        (),
    ),
    SHADOW_SLAM: (
        ((.25, (.24,.69), ((.36,.74),(.46,.82),(.62,.77))),),
        ((.20, (.15,.82), ((.26,.90),(.45,.90),(.62,.82))),),
        ((.19, (.09,.74), ((.24,.91),(.46,.90),(.61,.77))),),
        ((.20, (.08,.85), ((.21,.91),(.33,.78),(.35,.64))),
         (.16, (.69,.72), ((.76,.86),(.86,.90),(.94,.82)))),
        ((.20, (.08,.86), ((.20,.96),(.28,.88),(.38,.76))),
         (.17, (.67,.79), ((.75,.88),(.86,.92),(.95,.88)))),
        ((.19, (.14,.88), ((.22,.88),(.30,.84),(.33,.80))),),
    ),
}


def mint_energy(original):
    pixels = np.array(original)
    channels = pixels[:, :, :3].astype(np.float32) / 255
    light = .77 * channels.max(axis=2) + .23 * channels.mean(axis=2)
    # Keep a green midtone between the cool shadow and the near-white crest.
    tones = ((54, 116, 174, 231, 252), (89, 164, 210, 246, 255), (81, 141, 190, 237, 251))
    pixels[:, :, :3] = np.rint(np.stack([np.interp(light, (0, .34, .65, .88, 1), band)
                                        for band in tones], axis=2))
    pixels[:, :, 3] = np.rint(pixels[:, :, 3] * (.48 + .52 * light**.65))
    return Image.fromarray(pixels)


def shadow_energy(original, tracks, greens=INK_GREEN):
    pixels = np.array(original)
    light = pixels[:, :, :3].max(axis=2, keepdims=True).astype(np.float32) / 255
    density = pixels[:, :, 3:4].astype(np.float32) / 255
    ink = np.array((3, 4, 6)) + density*(7, 7, 10) + light*(8, 11, 13)
    short_side = min(original.size)
    for (width, *path), shade in zip(tracks, greens):
        track = (width*short_side/original.height, *path)
        matte = strand_matte(original.size, track, blur=max(.55, .013*short_side),
                             end_fade=1.7*width*short_side)
        colored_ink = np.array(shade)*(.70+.30*density)
        ink = ink*(1-matte) + colored_ink*matte
    pixels[:, :, :3] = np.rint(ink)
    return Image.fromarray(pixels)


def shadow_charge(original, info, index):
    pixels = np.array(original)
    power = pixels[:, :, :3].max(axis=2).astype(np.float32) / 255
    y, x = np.ogrid[:original.height, :original.width]
    # Tint a sector of the native spiral or flash shoulder. The brightest
    # part of the stock flash still reads as a dark core.
    sector = np.clip((x/original.width-.49)*5 + (y/original.height-.49)*1.7, 0, 1)
    shoulder = np.exp(-((power-.47)/.20)**2) * sector
    ink = np.array((5, 6, 9)) + power[:, :, None]*(22, 25, 28)
    glint = shoulder[:, :, None] * (.69 if index < 7 else .87)
    pixels[:, :, :3] = np.rint(ink*(1-glint) + (65, 116, 87)*glint)
    canvas = Image.fromarray(pixels)
    strength = FLAME_GROWTH[index]
    if strength == 0:
        return canvas

    layer = Image.new('RGBA', (canvas.width*3, canvas.height*3))
    draw = ImageDraw.Draw(layer)
    left, bottom, right, top = info['worldBounds']
    sx, sy = layer.width/(right-left), layer.height/(top-bottom)

    def point(x, y):
        return (x-left)*sx, (top-y)*sy

    # The tongues grow up the sides of the body while the existing fragments
    # return toward the center. Black stays opaque and the green is a thin vein.
    for x, y, height, width, lean, phase in (
        (-.22, -.53, .82, .17, -.15, .10),
        ( .53, -.54, .84, .19,  .15, .38),
        ( .36, -.71, .38, .15,  .19, .64),
    ):
        sway = lean + .11*sin(index*.8+phase*pi)
        samples = []
        for i in range(19):
            step = i/18
            curl = sway*step**2 + .055*sin(step*pi*2+phase)
            middle = x + curl*strength
            tip = y + height*strength*step
            radius = width*(1-step)**.8 * (.65+.35*sin(pi*step)**2) * strength**.5
            samples.append((middle, tip, radius))
        lhs = [point(cx-r, cy) for cx, cy, r in samples]
        rhs = [point(cx+r, cy) for cx, cy, r in reversed(samples)]
        draw.polygon(lhs+rhs, fill=(5, 5, 10, round(230*strength**.55)))
        stem = [point(cx+r*.34, cy) for cx, cy, r in samples[5:16]]
        draw.line(stem, fill=(55, 102, 76, round(167*strength)), width=3, joint='curve')
    canvas.alpha_composite(layer.resize(canvas.size, Image.Resampling.LANCZOS))
    return canvas


def impact_jelly(canvas, info, index):
    if index >= len(JELLY_HOPS):
        return
    x, width, squash, rise, strength = JELLY_HOPS[index]
    left, bottom, right, top = info['worldBounds']
    sx, sy = canvas.width/(right-left), canvas.height/(top-bottom)
    source = jellies()[0]
    w = max(1, round(width*sx))
    h = max(1, round(w*source.height/source.width*squash))
    mark = source.resize((w, h), Image.Resampling.LANCZOS)
    # The slam object's baked sprite scale registers this point just above
    # the landing plane. The squash opens out along the expanding shockwave.
    px = round((x-left)*sx - w/2)
    py = round((top+1.08-rise)*sy - h)
    if not (0 <= px < px+w <= canvas.width and 0 <= py < py+h <= canvas.height):
        raise ValueError('Quake impact jelly outside ' + info['sprite'])
    canvas.alpha_composite(opacity(mark, strength), (px, py))


def painted_clips():
    manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    group = next(group for group in manifest['groups'] if group['id'] == 'quake')
    clips = {}
    for row in group['rows']:
        for clip in row['clips']:
            name = clip['name']
            if name not in MINT_CLIPS | SHADOW_CLIPS:
                continue
            frames = []
            for i, info in enumerate(clip['frames']):
                original = rgba(SOURCE / info['file'])
                painted = (mint_energy(original) if name in MINT_CLIPS
                           else shadow_energy(original, SHADOW_STRANDS[name][i]))
                if name == 'Quake Blast':
                    impact_jelly(painted, info, i)
                frames.append((info, original, painted))
            clips[name] = (clip['fps'], frames)
    # The upgraded slam uses the basic flash's UVs. Its own sheet gives that
    # shared splash a dark body and two low green accents by the floor.
    fps, base = clips['Quake Blast']
    shadow = []
    for i, (info, original, _) in enumerate(base):
        painted = shadow_energy(original, SHADOW_STRANDS[SHADOW_SLAM][i], ((68, 118, 89), (51, 92, 71)))
        impact_jelly(painted, info, i)
        shadow.append((info, original, painted))
    clips[SHADOW_SLAM] = (fps, shadow)
    fps, charge = clips['Quake Charge']
    clips[SHADOW_CHARGE] = (fps, [(info, original, shadow_charge(original, info, i))
                                  for i, (info, original, _) in enumerate(charge)])
    # This charm effect shares the original neutral atlas with the dive pillars.
    dash = next(group for group in manifest['groups'] if group['id'] == 'dash')
    impact = next(clip for row in dash['rows'] for clip in row['clips']
                  if clip is not None and clip['name'] == 'Sharp Shadow Impact')
    frames = []
    for info in impact['frames']:
        original = rgba(SOURCE / info['file'])
        frames.append((info, original, sharp_impact(original)))
    clips[impact['name']] = (impact['fps'], frames)
    return clips


def atlas_key(clip, info):
    return SHADOW_SLAM if clip in (SHADOW_SLAM, SHADOW_CHARGE) else info['texturePathID']


def pack(output):
    size = (2048, 2048)
    atlases = {key: Image.new('RGBA', size) for key in ATLASES}
    occupied = {key: Image.new('1', size) for key in ATLASES}
    for name, (_, frames) in painted_clips().items():
        for info, _, painted in frames:
            key = atlas_key(name, info)
            rect = tuple(info['atlasRect'])
            left, top, right, bottom = rect
            tile = into_atlas(painted, info['uvCornerOrder'])
            if (key not in atlases or not (0 <= left < right <= size[0] and 0 <= top < bottom <= size[1])
                    or tile.size != (right-left, bottom-top) or occupied[key].crop(rect).getbbox()):
                raise ValueError('Invalid Quake texture tile: ' + info['sprite'])
            atlases[key].paste(tile, (left, top))
            occupied[key].paste(1, rect)
    output.mkdir(parents=True, exist_ok=True)
    for key, filename in ATLASES.items():
        atlases[key].save(output / filename, optimize=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    pack(parser.parse_args().output)

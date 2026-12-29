"""Paint Hazel's hair tie and stowed nail into the source animation drawings."""

from itertools import combinations

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, distance_transform_edt, find_objects, label
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve


INK = '#181722'


def restore_tuft(pixels, erase):
    """Continue the neighboring tones and silhouette through the old paint."""
    rows, cols = np.nonzero(erase)
    samples = np.full(erase.shape, -1, dtype=int)
    samples[rows, cols] = np.arange(len(rows))
    colors = pixels.astype(float) / 255
    colors[:, :, :3] *= colors[:, :, 3:]
    boundary = np.zeros((len(rows), 4))
    ids = np.arange(len(rows))
    equation_rows, equation_cols, coefficients = [ids], [ids], [np.full(len(rows), 4.)]
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        adjacent = samples[rows + dy, cols + dx]
        known = adjacent == -1
        boundary[known] += colors[rows[known] + dy, cols[known] + dx]
        equation_rows.append(ids[~known])
        equation_cols.append(adjacent[~known])
        coefficients.append(-np.ones((~known).sum()))
    equations = coo_matrix((np.concatenate(coefficients),
                            (np.concatenate(equation_rows), np.concatenate(equation_cols))),
                           shape=(len(rows), len(rows))).tocsc()
    fill = spsolve(equations, boundary)
    fill[:, :3] /= np.maximum(fill[:, 3:], .001)
    # Keep the ink edge compact rather than fading out through a blurred halo.
    fill[:, 3] = np.clip((fill[:, 3] - .33) / .44, 0, 1)
    fixed = pixels.copy()
    fixed[rows, cols] = np.rint(np.clip(fill, 0, 1) * 255).astype(np.uint8)
    # Re-ink the silhouette across the whole repair, including both joins.
    # A soft alpha ramp here leaves a grey gap against bright backgrounds.
    band = binary_dilation(erase, iterations=2)
    alpha = fixed[:, :, 3]
    alpha[band] = np.clip((alpha[band].astype(float)-88)*3.2, 0, 255)
    edge = distance_transform_edt(alpha >= 128)
    rim = band & (alpha > 0) & (edge <= 3)
    fixed[rim, :3] = (22, 19, 28)
    ink = np.clip((3.1 - edge[rows, cols]) / 1.65, 0, 1)[:, None]
    fixed[rows, cols, :3] = np.rint(fixed[rows, cols, :3] * (1-ink) + (24, 23, 34) * ink)
    return Image.fromarray(fixed)


def retie_cherries(pose, rear=False):
    sprite, ax, ay = pose
    pixels = np.array(sprite)
    r, g, b, a = pixels.astype(np.int16).transpose(2, 0, 1)
    red = (a > 175) & (r > 95) & (r - g > 32) & (r - b > 26) & (abs(g-b) < 24)
    parts, _ = label(red)
    blobs = []
    for index, (rows, columns) in enumerate(find_objects(parts), 1):
        area = (parts[rows, columns] == index).sum()
        if area >= 24:
            center = np.array([(columns.start + columns.stop - 1) / 2,
                               (rows.start + rows.stop - 1) / 2])
            blobs.append((index, area, center))

    # The two red fruits sit together above the costume badge. The original
    # stem is a third, smaller warm shape next to them.
    pairs = [(left, right) for left, right in combinations(blobs, 2)
             if min(left[1], right[1]) > 150 and 13 < np.linalg.norm(left[2] - right[2]) < 29]
    if not pairs:
        raise ValueError('Could not locate both original hair cherries')
    left, right = sorted(max(pairs, key=lambda pair: pair[0][1] * pair[1][1]),
                         key=lambda part: part[2][0])
    middle = (left[2] + right[2]) / 2
    stems = [part for part in blobs if part[0] not in (left[0], right[0])
             and part[2][1] < middle[1] and np.linalg.norm(part[2] - middle) < 27]
    stem = min(stems, key=lambda part: np.linalg.norm(part[2] - middle), default=None)

    fruit = np.isin(parts, (left[0], right[0]))
    erase = distance_transform_edt(~fruit) < 5.4
    if stem is not None:
        erase |= distance_transform_edt(parts != stem[0]) < 7.1

    # Leave the unchanged edge pixels as boundary samples for the repair.
    erase[[0, -1], :] = False
    erase[:, [0, -1]] = False
    sprite = restore_tuft(pixels, erase)

    span = np.linalg.norm(left[2] - right[2])
    scale = min(1.15, max(.77, span / 21))
    tangent = (right[2] - left[2]) / span
    inward = np.array([-tangent[1], tangent[0]])
    root = middle + (3.0, 0.0) + inward * (4.5 * scale)
    paint = Image.new('RGBA', (sprite.width * 3, sprite.height * 3))
    draw = ImageDraw.Draw(paint)

    def point(x, y):
        return tuple(3 * (root + scale * (x * tangent + y * inward)))

    if not rear:
        # Rebuild the small tied lock under the fruit. The original stem
        # crossed the silhouette; interpolation alone blurs hair into mask.
        # Split the fill at the mask seam instead of diffusing the dark
        # edge of the horn into the pale face and the silver hair.
        yy, xx = np.nonzero(erase)
        uv = np.column_stack((xx, yy)) - root
        u = uv @ tangent / scale
        values = np.array(sprite)
        border = distance_transform_edt(values[:, :, 3] >= 128)[yy, xx]
        inside = border > 3
        face = (u < -13) & inside
        hair = (u >= -13) & inside
        # Extend the mask colour from the undamaged part of each scanline.
        # A constant skin swatch creates a visible circular patch on the mask.
        for row in np.unique(yy[face]):
            cols = xx[face & (yy == row)]
            start = int(cols.min())
            strip = pixels[row, max(0, start-9):start]
            samples = strip[(strip[:, 3] > 225) & (strip[:, 0] > 162)]
            if len(samples):
                values[row, cols, :3] = np.median(samples[-4:, :3], axis=0)
        values[yy[hair], xx[hair], :3] = (174, 160, 170)
        sprite = Image.fromarray(values)
        lock = Image.new('RGBA', paint.size)
        brush = ImageDraw.Draw(lock)
        outline = [point(x, y) for x, y in (
            (-13, 9), (-15, 1), (-14, -6), (-9, -12), (-1, -15),
            (8, -15), (15, -11), (19, -5), (20, 3), (16, 9), (7, 12))]
        brush.polygon(outline, fill='#a798a3')
        brush.line(outline[:9], fill=INK, width=round(9*scale), joint='curve')
        brush.line([point(-9,-6), point(-4,-10), point(5,-11), point(12,-8)],
                   fill='#d1bfc4', width=round(6*scale), joint='curve')
        patch = np.array(lock.resize(sprite.size, Image.Resampling.LANCZOS))
        edge = distance_transform_edt(np.asarray(sprite)[:, :, 3] >= 128)
        patch[:, :, 3] = np.rint(patch[:, :, 3] * np.clip(edge - 2, 0, 1))
        sprite.alpha_composite(Image.fromarray(patch))
        # Join the contour at surviving ink on either side of the old fruit.
        # Extending the line past the erased area avoids two one-pixel gaps.
        iy, ix = np.nonzero((~erase) & (pixels[:, :, 3] > 180)
                            & (pixels[:, :, :3].max(axis=2) < 65))

        def join(y):
            x0, y0 = np.array(point(-14, y)) / 3
            dist = (ix-x0)**2 + (iy-y0)**2
            index = dist.argmin()
            return (3*ix[index], 3*iy[index]) if dist[index] < 13**2 else point(-14, y)

        seam = Image.new('RGBA', paint.size)
        path = [join(-15), point(-14, -7), point(-15, 0), point(-14, 8), join(15)]
        ImageDraw.Draw(seam).line(path, fill=INK, width=round(10*scale), joint='curve')
        marks = np.array(seam.resize(sprite.size, Image.Resampling.LANCZOS))
        marks[:, :, 3] = np.minimum(marks[:, :, 3], np.asarray(sprite)[:, :, 3])
        sprite.alpha_composite(Image.fromarray(marks))

    # A low ribbon bends around the gathered lock. Both berries hang from it
    # on short stems, with the outer one half a step behind the near fruit.
    ribbon = [point(-10, -5), point(-7, -8), point(-2, -10), point(4, -11), point(9, -10)]
    draw.line(ribbon, fill=INK, width=round(16 * scale), joint='curve')
    draw.line(ribbon, fill='#9a515f', width=round(8 * scale), joint='curve')
    draw.line([point(-1, -8), point(4, -10), point(8, -9)], fill='#d58887', width=3)
    for x, y, radius, color in ((7, 0, 6.4, '#c85765'), (-4, 3, 7.4, '#dc6d74')):
        stem_path = [point(1, -8), point(x * .65, -6), point(x, y - 3)]
        draw.line(stem_path, fill=INK, width=round(10 * scale), joint='curve')
        draw.line(stem_path, fill='#9a515f', width=round(5 * scale), joint='curve')
        cx, cy = point(x, y)
        rr = 3 * scale * radius
        draw.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), fill=color, outline=INK, width=round(6 * scale))
        draw.ellipse((cx-rr*.52, cy-rr*.54, cx-rr*.10, cy-rr*.29), fill='#f3a39b')
    sprite.alpha_composite(paint.resize(sprite.size, Image.Resampling.LANCZOS))
    return sprite, ax, ay


def paint_stowed_nail(pose, shoulder, rear=False):
    """Redraw the shoulder seam and metal where the cloak leaves it visible."""
    sprite, ax, ay = pose
    paint = Image.new('RGBA', (sprite.width * 3, sprite.height * 3))
    draw = ImageDraw.Draw(paint)
    sx, sy = shoulder

    def points(coords):
        return [(3 * (ax + sx + x), 3 * (ay + sy + y)) for x, y in coords]

    if rear:
        blade = [(-8, -13), (1, -18), (15, -7), (22, -8), (42, 4),
                 (60, 21), (79, 50), (52, 35), (30, 22), (11, 9), (12, 4)]
        draw.polygon(points(blade), fill='#929397', outline=INK, width=8)
        draw.polygon(points([(16, 0), (23, -5), (40, 6), (59, 24), (74, 45), (52, 28)]), fill='#b6b4b5')
        # The same dark cloth folds over the lower blade at its keeper.
        draw.polygon(points([(35, 6), (44, 12), (33, 26), (24, 21)]), fill='#45424d', outline=INK, width=6)
        draw.line(points([(36, 8), (27, 20)]), fill='#6d6570', width=4)
        draw.line(points([(-5, -12), (7, -2)]), fill='#b9b7b9', width=5)
    else:
        fold = [(7, -14), (15, -8), (4, 6), (-5, 17), (-14, 28), (-9, 16), (-4, 4)]
        draw.polygon(points(fold), fill='#36333e')
        draw.line(points([(-13, 25), (-6, 18), (3, 7)]), fill='#66606b', width=4)
        grip = [(5, -14), (12, -10), (10, -4), (3, 4), (0, 4), (-3, 1)]
        draw.polygon(points(grip), fill='#85848c', outline=INK, width=6)
        draw.line(points([(6, -11), (9, -9), (4, -2)]), fill='#a9a6aa', width=4)
        draw.line(points([(-6, 4), (0, 6), (6, 4)]), fill='#5e5762', width=7)

    # Keep the cape's silhouette and all of the ponytail, including its ink.
    # Paint on the cloth side of the seam, even when the curl swings across it.
    original = np.asarray(sprite).astype(np.float32)
    opaque = original[:, :, 3] / 255
    value = original[:, :, :3].max(axis=2)
    bright = (value > 113) & (opaque > .65)
    clearance = distance_transform_edt(~bright)
    cloth = np.clip((value - 24) / 24, 0, 1) * np.clip((110 - value) / 32, 0, 1)
    coverage = opaque * cloth * np.clip((clearance - 3.2) / 2, 0, 1)
    strokes = np.array(paint.resize(sprite.size, Image.Resampling.LANCZOS))
    weight = strokes[:, :, 3] / 255 * coverage
    original[:, :, :3] += (strokes[:, :, :3] - original[:, :, :3]) * weight[:, :, None]
    return Image.fromarray(np.rint(original).astype(np.uint8)), ax, ay

"""Compare Test 88 animation inputs against the separate Steam legacy depot."""
import csv
import gc
import sys
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator


class Game:
    def __init__(self, root):
        self.root = Path(root)
        data = self.read("globalgamemanagers")
        self.version = data.unity_version
        self.scenes = [Path(s).stem for s in next(
            o for o in data.objects.values() if o.type.name == "BuildSettings"
        ).read().scenes]
        self.gen = TypeTreeGenerator(self.version)
        self.gen.load_local_dll_folder(str(self.root / "Managed"))

    def read(self, name):
        env = UnityPy.load(str(self.root / name))
        if hasattr(self, "gen"):
            env.typetree_generator = self.gen
        return next(a for a in env.assets if a.name == name)

    def library(self, scene, ref, old=False):
        name = "resources.assets" if not scene else "sharedassets%d.assets" % self.scenes.index(scene)
        objects = self.read(name).objects
        if old:
            # The collection and library IDs changed between exports.
            signature = ref
            matches = [o for o in objects.values() if o.type.name == "MonoBehaviour"
                       and o.get_raw_data()[32:44] == signature]
            if len(matches) != 1:
                raise ValueError((scene, name, len(matches)))
            obj = matches[0]
        else:
            obj = objects[ref]
        clips = obj.read_typetree()["clips"]
        collections = {}
        rows = []
        for c in clips:
            frames = []
            for frame in c["frames"]:
                ptr = frame["spriteCollection"]
                assert ptr["m_FileID"] == 0, (name, ptr)
                key = ptr["m_PathID"]
                if key not in collections:
                    collections[key] = objects[key].read_typetree()
                col = collections[key]
                sid = frame["spriteId"]
                sprite = col["spriteDefinitions"][sid]
                xy = tuple(round(p[k], 5) for p in sprite["positions"] for k in ("x", "y"))
                frames.append((col["spriteCollectionName"], sid, sprite["name"], xy))
            rows.append((c["name"], c["fps"], c["wrapMode"], c["loopStart"], frames))
        return obj.get_raw_data()[32:44], rows, obj.path_id


def validate_difference(scene, clip, index, first, second):
    # The replacement quad uses its own anchor, independent of TK2D bounds.
    variant = clip.removesuffix(" Quick")
    if scene or variant not in ("Slug Turn B", "Slug Turn BS", "Slug Turn S") or index >= 3:
        raise ValueError((scene, clip, index, first, second))
    if first[:3] != second[:3]:
        if variant == "Slug Turn S" or index not in (0, 2) or first[0] != second[0]:
            raise ValueError((clip, index, first, second))
        prefix = "combo" if variant.endswith("BS") else "blocker"
        if (first[2], second[2]) != (f"{prefix}_slug001{2-index}", f"{prefix}_slug001{index}"):
            raise ValueError((clip, index, first, second))


def prepare(root, table, output):
    legacy = Game(root)
    if legacy.version != "2020.2.2f1":
        raise ValueError(legacy.version)
    _, clips, ident = legacy.library(None, 19580)
    # Release UnityPy asset cycles while the native type generator is alive.
    gc.collect()
    with open("docs/v1.0/frames.csv", encoding="utf-8-sig", newline="") as f:
        reference = {(int(r["slot"]), int(r["frame"])):r for r in csv.DictReader(f)
                     if r["library"] == "20600"}
    changes = {}
    with open(output, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        for slot, (name, _, _, _, frames) in enumerate(clips):
            for i, (col, sid, sprite, _) in enumerate(frames):
                r = reference.pop((slot, i))
                if (name, col) != (r["clip"], r["collection"]):
                    raise ValueError((name, col, slot, i))
                original = (col, int(r["spriteID"]), r["sprite"])
                if original != (col, sid, sprite):
                    validate_difference(None, name, i, original, (col, sid, sprite))
                    changes[f"{name}|{i}|{r['sprite']}"] = f"{name}|{i}|{sprite}"
                writer.writerow([ident, slot, name, i, "", col, sid, sprite])
    if reference or len(changes) != 8:
        raise ValueError("Unexpected legacy frame set")
    rows = Path(table).read_bytes().splitlines(keepends=True)
    for i, row in enumerate(rows):
        key, tail = row.split(b"\t", 1)
        if key.decode() in changes:
            rows[i] = changes.pop(key.decode()).encode() + b"\t" + tail
    if changes:
        raise ValueError(changes)
    Path(table).write_bytes(b"".join(rows))


def main():
    current, legacy = map(Game, sys.argv[1:3])
    print(current.version, "->", legacy.version)
    assert legacy.version == "2020.2.2f1"
    for level, lib in [(None,20600),(242,48),(337,55),(338,15),(339,22),(345,19),(290,94),(407,264)]:
        scene = current.scenes[level] if level else None
        signature, expected, _ = current.library(scene, lib)
        _, actual, ident = legacy.library(scene, signature, True)
        print(scene or "Hero", lib, "->", ident, len(actual), "clips",
              sum(len(c[-1]) for c in actual), "frames", flush=True)
        if len(expected) != len(actual):
            raise ValueError(scene)
        for a, b in zip(expected, actual):
            if a[:4] != b[:4] or len(a[-1]) != len(b[-1]):
                raise ValueError((scene, a[:4], b[:4]))
            for i, (first, second) in enumerate(zip(a[-1], b[-1])):
                if first != second:
                    validate_difference(scene, a[0], i, first, second)
                    print(a[0], i, first[2], "->", second[2])
        gc.collect()


if __name__ == "__main__":
    if sys.argv[1] == "--prepare":
        prepare(*sys.argv[2:])
    else:
        main()

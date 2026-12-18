"""Meeting 4 checks fixed in protocol-m4.md (no classifier result is used to choose).

    python scripts/m4_checks.py cat      # is the real cat unchanged? + full sheets
    python scripts/m4_checks.py probe    # background-only shortcut probe (needs runs)

cat   -> evidence/m4-cat-check.json, evidence/m4-all-<pool>.jpg
probe -> evidence/m4-shortcut.json, evidence/m4-shortcut-examples.jpg
"""

import argparse
import json
import statistics
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from synthdata.config import TARGET_INDEX
from synthdata.data import photos
from synthdata.inputs import background_mask, outpaint_inputs, source_photo
from synthdata.pools import read_manifest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
INPAINT = ("m4-background-one", "m4-backgrounds")
OUTPAINT = ("m4-outpaint-1.25", "m4-outpaint-1.5", "m4-outpaint-2.0")
POOLS = (*INPAINT, *OUTPAINT)
# Added after the first validation results (see protocol-m4.md): a model that never
# saw a generated image (same recipe as m1-oversample, retrained so that its
# model.pt exists here) and real backgrounds as the reference level.
REFERENCE = "m4-ref-oversample"
REAL = "real-val-backgrounds"
EDGE = 4  # pixels ignored next to the cat outline (soft blending of keep_cat)
GREY = (127, 127, 127)


def ok_records(name):
    pool = ROOT / "pools" / name
    return [
        r
        for r in read_manifest(pool)
        if r["status"] == "ok" and (pool / r["file"]).exists()
    ]


def cat_region(source, grow=0):
    """Boolean array: True on the cat (trimap pet), optionally grown or shrunk."""
    cat = ImageOps.invert(background_mask(source))  # white on the cat
    if grow > 0:
        cat = cat.filter(ImageFilter.MaxFilter(2 * grow + 1))
    elif grow < 0:
        cat = cat.filter(ImageFilter.MinFilter(-2 * grow + 1))
    return np.asarray(cat) > 127


def cat_check():
    out = {}
    for name in POOLS:
        diffs = []
        for r in ok_records(name):
            photo = source_photo(r["source"])
            image = Image.open(ROOT / "pools" / name / r["file"]).convert("RGB")
            if name in INPAINT:
                region = cat_region(r["source"], grow=-EDGE)
                a = np.asarray(photo, dtype=np.float32)[region]
                b = np.asarray(image, dtype=np.float32)[region]
            else:
                _, _, small, offset = outpaint_inputs(photo, r["outpaint_scale"])
                inner = small.width
                box = (offset + 8, offset + 8, offset + inner - 8, offset + inner - 8)
                a = np.asarray(small.crop((8, 8, inner - 8, inner - 8)), np.float32)
                b = np.asarray(image.crop(box), np.float32)
            diffs.append(float(np.abs(a - b).mean()))
        out[name] = {
            "images": len(diffs),
            "mean_abs_diff_0_255": round(statistics.mean(diffs), 3),
            "max_abs_diff_0_255": round(max(diffs), 3),
        }
        print(name, out[name])
    (EVIDENCE / "m4-cat-check.json").write_text(json.dumps(out, indent=2) + "\n")


def full_sheet(name, size=128, columns=11):
    records = read_manifest(ROOT / "pools" / name)
    rows = -(-len(records) // columns)
    sheet = Image.new("RGB", (columns * size, rows * (size + 14)), "white")
    draw = ImageDraw.Draw(sheet)
    for i, r in enumerate(records):
        x, y = (i % columns) * size, (i // columns) * (size + 14)
        image = Image.open(ROOT / "pools" / name / r["file"]).convert("RGB")
        sheet.paste(ImageOps.fit(image, (size, size)), (x, y + 14))
        label = f"#{i}" + ("" if r["status"] == "ok" else " BLOCKED")
        draw.text((x + 3, y + 1), label, fill="black")
    sheet.save(EVIDENCE / f"m4-all-{name}.jpg", quality=85)


def background_only(name, record):
    """The inpainted image with the cat (grown by a few pixels) painted grey."""
    image = Image.open(ROOT / "pools" / name / record["file"]).convert("RGB")
    region = cat_region(record["source"], grow=6)
    array = np.asarray(image).copy()
    array[region] = GREY
    return Image.fromarray(array)


def real_background_only(image):
    """A validation photo (any breed) with its annotated animal painted grey."""
    photo = source_photo(image)
    region = cat_region(image, grow=6)
    array = np.asarray(photo).copy()
    array[region] = GREY
    return Image.fromarray(array)


def probe():
    import torch

    from synthdata.train import load_checkpoint, pick_device, predict

    device = pick_device("auto")
    sets = {}
    for name in INPAINT:
        records = ok_records(name)
        sets[name] = ([background_only(name, r) for r in records], records)
    val = [p for p in photos("val") if cat_region(p.image).mean() >= 0.02]
    sets[REAL] = (
        [real_background_only(p.image) for p in val],
        [{"prompt": p.breed} for p in val],
    )
    examples = [sets[INPAINT[0]][0][i] for i in range(3)]
    examples += [sets[INPAINT[1]][0][i] for i in range(5)]
    sheet = Image.new("RGB", (8 * 160, 160), "white")
    for i, image in enumerate(examples):
        sheet.paste(image.resize((160, 160)), (i * 160, 0))
    sheet.save(EVIDENCE / "m4-shortcut-examples.jpg", quality=90)

    out = {}
    for run in (REFERENCE, *POOLS):
        out[run] = {}
        for probe_set, (images, records) in sets.items():
            share, p_mau, by_scene = [], [], {}
            for seed in range(5):
                path = ROOT / "runs" / run / f"seed-{seed}" / "model.pt"
                model = load_checkpoint(path, device)
                prob = predict(model, images, device)
                called = prob.argmax(1) == TARGET_INDEX
                share.append(float(called.mean()))
                p_mau.append(float(prob[:, TARGET_INDEX].mean()))
                for r, c in zip(records, called, strict=True):
                    by_scene.setdefault(r["prompt"], []).append(bool(c))
                del model
                torch.cuda.empty_cache()
            out[run][probe_set] = {
                "images": len(images),
                "share_called_mau_mean": round(statistics.mean(share), 4),
                "share_called_mau_sd": round(statistics.stdev(share), 4),
                "share_called_mau_per_seed": [round(s, 4) for s in share],
                "mean_p_mau": round(statistics.mean(p_mau), 4),
                "share_called_mau_by_scene": {
                    k: round(sum(v) / len(v), 4) for k, v in by_scene.items()
                },
            }
            print(run, probe_set, out[run][probe_set]["share_called_mau_mean"])
    (EVIDENCE / "m4-shortcut.json").write_text(json.dumps(out, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["cat", "probe"])
    args = parser.parse_args()
    if args.stage == "cat":
        cat_check()
        for name in POOLS:
            full_sheet(name)
    else:
        probe()


if __name__ == "__main__":
    main()

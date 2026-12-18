"""Meeting 4 report: inpainted backgrounds and outpainted framing.

    python scripts/report_m4.py draft
    python scripts/report_m4.py validation   # lock the two choices (before test)
    python scripts/report_m4.py final        # add the chosen runs' test results

Writes the "# Meeting 4" section of EXPERIMENTS.md (earlier sections untouched).
Hand-written text is included from evidence/m4-*.md; the pixel check and the
shortcut probe come from scripts/m4_checks.py.
"""

import argparse
import hashlib
import json
import statistics
from datetime import UTC, datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
from report_m2 import (
    LABELS,
    METRICS,
    confusion,
    existing,
    mean,
    overview_plot,
    paired,
    pool_stats,
    read_run,
    seed_table,
    summary_table,
    tile,
    write_csv,
)

from synthdata.inputs import background_mask, overlay, source_photo
from synthdata.pools import read_manifest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
BASELINES = (
    "m1-real",
    "m1-oversample",
    "m1-augment-strong",
    "m2-base",
    "m3-strength-0.9",
    "m3-ip-0.3",
)
INPAINT = [("m4-background-one", 1), ("m4-backgrounds", 5)]
OUTPAINT = [(f"m4-outpaint-{s}", s) for s in (1.25, 1.5, 2.0)]
SWEEPS = {
    "inpaint": ("number of background prompts", INPAINT, "m4-backgrounds"),
    "outpaint": ("outpaint scale", OUTPAINT, "m4-outpaint-1.5"),
}
POOLS = tuple(n for _, runs, _ in SWEEPS.values() for n, _ in runs)
INPAINT_NAMES = [n for n, _ in INPAINT]
REFERENCE = "m4-ref-oversample"
PROBE_SETS = (
    ("m4-background-one", "generated sofa"),
    ("m4-backgrounds", "generated 5 scenes"),
    ("real-val-backgrounds", "real validation photos"),
)
MARKER = "\n# Meeting 4"
EXAMPLE_SOURCES = ("Egyptian_Mau_104", "Egyptian_Mau_123", "Egyptian_Mau_153")


def load(name):
    path = EVIDENCE / name
    return json.loads(path.read_text()) if path.exists() else {}


def pool_table(names, cat):
    lines = [
        "| Pool | Mode | Setting | Prompts | Source photos | Usable / attempts | "
        "Safety-blocked | s per image | Cat / photo pixels changed (0–255) |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name in names:
        s = pool_stats(name)
        settings = json.loads((ROOT / "pools" / name / "pool.json").read_text())
        setting = (
            f"scale {settings['outpaint_scale']}"
            if settings["mode"] == "outpaint"
            else f"{len(settings['prompts'])} background(s)"
        )
        c = cat.get(name)
        changed = (
            f"{c['mean_abs_diff_0_255']:.2f} (max {c['max_abs_diff_0_255']:.2f})"
            if c
            else "–"
        )
        lines.append(
            f"| `{name}` | {settings['mode']} | {setting} | {s['prompts']} | "
            f"{len(settings['sources'])} | {s['usable']} / {s['attempts']} | "
            f"{s['blocked']} | {s['seconds']:.1f} | {changed} |"
        )
    return "\n".join(lines)


def sweep_plot(val, base, path):
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
    styles = {
        "m1-oversample": ("grey", "--"),
        "m1-augment-strong": ("grey", "-."),
        "m2-base": ("C3", "-"),
        "m3-strength-0.9": ("C1", "-"),
        "m3-ip-0.3": ("C2", "-"),
    }
    for col, (mode, (xlabel, runs, _)) in enumerate(SWEEPS.items()):
        runs = [(n, x) for n, x in runs if n in val]
        xs = [x for _, x in runs]
        for row, metric in enumerate(METRICS):
            ax = axes[row][col]
            for seed in range(5):
                ax.plot(
                    xs,
                    [val[n][seed][metric] for n, _ in runs],
                    "o-",
                    alpha=0.55,
                    color=f"C{seed + 4}",
                    label=f"seed {seed}" if (row, col) == (0, 0) else None,
                )
            ax.plot(
                xs,
                [mean(val[n], metric) for n, _ in runs],
                "kD-",
                ms=8,
                label="mean" if (row, col) == (0, 0) else None,
            )
            for name, (colour, style) in styles.items():
                ax.axhline(
                    mean(base[name], metric),
                    color=colour,
                    ls=style,
                    lw=1.3,
                    label=f"{name} (mean)" if (row, col) == (0, 0) else None,
                )
            ax.set_xticks(xs)
            ax.set_xlabel(xlabel)
            ax.set_ylim((0.4, 1.0) if metric == METRICS[0] else (0.82, 0.95))
            ax.grid(axis="y", alpha=0.25)
            if col == 0:
                ax.set_ylabel(LABELS[metric])
            if row == 0:
                ax.set_title(mode)
    fig.legend(
        *axes[0][0].get_legend_handles_labels(),
        loc="outside lower center",
        ncol=6,
        fontsize=8,
    )
    fig.suptitle("Validation, all five seeds, against Meetings 1–3 (means)")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def shortcut_plot(shortcut, val, path):
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
    names = [n for n in (REFERENCE, *POOLS) if n in shortcut]
    width = 0.27
    ax = axes[0]
    for k, (probe, label) in enumerate(PROBE_SETS):
        means = [100 * shortcut[n][probe]["share_called_mau_mean"] for n in names]
        sds = [100 * shortcut[n][probe]["share_called_mau_sd"] for n in names]
        xs = [i + (k - 1) * width for i in range(len(names))]
        ax.bar(xs, means, width, yerr=sds, capsize=3, label=f"backgrounds: {label}")
    ax.set_xticks(
        range(len(names)),
        [n.removeprefix("m4-") for n in names],
        rotation=25,
        ha="right",
    )
    ax.set_ylabel("% of background-only images called Egyptian Mau")
    ax.set_title("Shortcut probe (animal painted grey)")
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    ax = axes[1]
    runs = [n for n in (*BASELINES, *POOLS) if n in val]
    values = [confusion(n)[1] for n in runs]
    colours = ["C7" if n.startswith(("m1-", "m2-", "m3-")) else "C0" for n in runs]
    ax.bar(range(len(runs)), values, color=colours)
    ax.set_xticks(
        range(len(runs)), [n.removeprefix("m4-") for n in runs], rotation=35, ha="right"
    )
    ax.set_ylabel("other-breed validation photos called Mau, per model")
    ax.set_title("False Egyptian Mau on validation (of 140; all are Bengals)")
    ax.grid(axis="y", alpha=0.25)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def example_sheet(path, size=170):
    """Per example photo: mask, inpainted (one / several scenes), outpainted."""
    columns = [
        ("mask (red)", None),
        ("one scene", "m4-background-one"),
        ("5 scenes (a)", "m4-backgrounds"),
        ("5 scenes (b)", "m4-backgrounds"),
        ("outpaint 1.25", "m4-outpaint-1.25"),
        ("outpaint 1.5", "m4-outpaint-1.5"),
        ("outpaint 2.0", "m4-outpaint-2.0"),
    ]
    records = {
        name: read_manifest(ROOT / "pools" / name) for _, name in columns if name
    }
    sheet = Image.new(
        "RGB", (len(columns) * size, len(EXAMPLE_SOURCES) * (size + 18)), "white"
    )
    draw = ImageDraw.Draw(sheet)
    for r, source in enumerate(EXAMPLE_SOURCES):
        y = r * (size + 18)
        used = {}
        for c, (label, name) in enumerate(columns):
            x = c * size
            if name is None:
                image = overlay(source_photo(source), background_mask(source))
                image = image.resize((size, size))
                caption = f"{label} {source.removeprefix('Egyptian_Mau_')}"
            else:
                matches = [
                    rec
                    for rec in records[name]
                    if rec["source"] == source and rec["status"] == "ok"
                ]
                rec = matches[used.get(name, 0)]
                used[name] = used.get(name, 0) + 1
                image = tile(ROOT / "pools" / name / rec["file"], size)
                scene = rec["prompt"].split(" on ")[-1].split(" in a ")[0]
                caption = f"{label}" if "outpaint" in name else f"{label}: {scene}"
            sheet.paste(image, (x, y + 18))
            draw.text((x + 3, y + 3), caption[:30], fill="black")
    sheet.save(path, quality=90)


def shortcut_table(shortcut):
    lines = [
        "| Model | Trained on | Generated sofa backgrounds called Mau, % | "
        "Generated 5-scene backgrounds, % | Real validation backgrounds, % | "
        "Other breeds→Mau on validation, per model |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    trained = {
        REFERENCE: "real photos only (= m1-oversample)",
        "m4-background-one": "inpainted, one scene",
        "m4-backgrounds": "inpainted, five scenes",
    }
    for n in (REFERENCE, *POOLS):
        if n not in shortcut:
            continue
        cells = [
            f"{100 * shortcut[n][k]['share_called_mau_mean']:.1f} ± "
            f"{100 * shortcut[n][k]['share_called_mau_sd']:.1f}"
            for k, _ in PROBE_SETS
        ]
        mode = trained.get(n, f"outpainted, scale {n.rsplit('-', 1)[1]}")
        lines.append(f"| {n} | {mode} | {' | '.join(cells)} | {confusion(n)[1]:.1f} |")
    return "\n".join(lines)


def scene_table(shortcut):
    runs = [n for n in (REFERENCE, *INPAINT_NAMES) if n in shortcut]
    scenes = list(shortcut[runs[0]]["m4-backgrounds"]["share_called_mau_by_scene"])
    lines = [
        "| Scene of the background-only image | " + " | ".join(runs) + " |",
        "| --- |" + " ---: |" * len(runs),
    ]
    for scene in scenes:
        short = scene.removeprefix("a photo of an Egyptian Mau cat ")
        values = [
            100 * shortcut[n]["m4-backgrounds"]["share_called_mau_by_scene"][scene]
            for n in runs
        ]
        lines.append(f"| {short} | " + " | ".join(f"{v:.0f} %" for v in values) + " |")
    return "\n".join(lines)


def write_section(text):
    path = ROOT / "EXPERIMENTS.md"
    old = path.read_text(encoding="utf-8")
    head = old.split(MARKER)[0].rstrip("\n")
    later = "\n# Final Comparison"  # keep the section written by report_final.py
    tail = later + old.split(later, 1)[1] if later in old else ""
    path.write_text(head + "\n" + text.rstrip("\n") + "\n" + tail, encoding="utf-8")


def include(name):
    path = EVIDENCE / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["draft", "validation", "final"])
    args = parser.parse_args()
    decision_path = EVIDENCE / "m4-decision.json"
    names = existing(POOLS)
    val = {n: read_run(n) for n in names}
    base = {n: read_run(n) for n in BASELINES}
    cat = load("m4-cat-check.json")
    shortcut = load("m4-shortcut.json")

    if args.stage == "validation":
        if decision_path.exists():
            raise SystemExit("Meeting 4 decision already locked; refusing to overwrite.")
        if set(names) != set(POOLS):
            raise SystemExit(f"runs missing: {set(POOLS) - set(names)}")
        if existing(POOLS, "test-results.json"):
            raise SystemExit("A Meeting 4 run was already tested.")
        chosen = {
            mode: max(
                (n for n, _ in runs),
                key=lambda n, default=default: (
                    mean(val[n], METRICS[0]),
                    mean(val[n], METRICS[1]),
                    n == default,
                ),
            )
            for mode, (_, runs, default) in SWEEPS.items()
        }
        decision = {
            "recorded_utc": datetime.now(UTC).isoformat(),
            "chosen": chosen,
            "rule": "Per mode: highest mean validation Mau recall; tie: macro-F1; "
            "then m4-backgrounds / m4-outpaint-1.5.",
            "validation_sha256": {
                n: hashlib.sha256(
                    (ROOT / "runs" / n / "results.json").read_bytes()
                ).hexdigest()
                for n in POOLS
            },
        }
        decision_path.write_text(json.dumps(decision, indent=2), encoding="utf-8")
    elif args.stage == "final":
        decision = json.loads(decision_path.read_text())
        for n, digest in decision["validation_sha256"].items():
            actual = hashlib.sha256((ROOT / "runs" / n / "results.json").read_bytes())
            assert actual.hexdigest() == digest, f"{n} changed after the decision"
    else:
        decision = None

    pools = [n for n in POOLS if (ROOT / "pools" / n / "pool.json").exists()]
    if names:
        write_csv({**base, **val}, EVIDENCE / "m4-val-metrics.csv")
        sweep_plot(val, base, EVIDENCE / "m4-val-sweeps.png")
        overview_plot({**base, **val}, EVIDENCE / "m4-val-overview.png", "val")
    if shortcut:
        shortcut_plot(shortcut, {**base, **val}, EVIDENCE / "m4-shortcut.png")
    if set(pools) == set(POOLS):
        example_sheet(EVIDENCE / "m4-examples.jpg")

    text = f"""
# Meeting 4 — Editing Training Photos

Plan, prompts and decision rule were fixed before generating:
[protocol-m4.md](protocol-m4.md). Commands: [scripts/run_m4.py](scripts/run_m4.py);
checks: [scripts/m4_checks.py](scripts/m4_checks.py). Inpainting repaints only
what the Oxford-IIIT Pet trimap marks as background or fur edge and then pastes
the real cat back; outpainting shrinks the whole photo into the centre and
paints a new border around it. Both use only the Egyptian Mau **training**
photos (inpainting 14, because `Egyptian_Mau_165` has an annotation with no cat).

## Pools

{pool_table(pools, cat)}

"Cat / photo pixels changed" is the mean absolute difference (0–255) to the
source photo inside the cat region of the trimap (shrunk by 4 px to skip the
blended outline) for inpainting, and inside the pasted-back photo for
outpainting: 0 means the real pixels are kept exactly.
Contact sheets (source next to each of the first 24 images; red = repainted):
{", ".join(f"[{n}](pools/{n}/contact-sheet.jpg)" for n in pools)}.
All 110 attempts of every pool:
{", ".join(f"[{n}](evidence/m4-all-{n}.jpg)" for n in pools)}.

Each row starts from the same training photo:

![Examples](evidence/m4-examples.jpg)

{include("m4-observations.md")}
"""
    if names:
        text += f"""
## Validation — every seed

{seed_table(val)}

### Summary (Δ against the Meeting 2 pool `m2-base`)

{summary_table({**base, **val})}

![Sweeps](evidence/m4-val-sweeps.png)

![All runs](evidence/m4-val-overview.png)
"""
    if shortcut:
        text += f"""
### Shortcut test

Every usable inpainted image with the cat painted grey, so that only the
generated background is left (examples: three sofa backgrounds, then the five
scenes). Controls added after the first results (see the protocol): a model
that never saw a generated image (`{REFERENCE}`, identical to `m1-oversample`
on validation) and the 160 real validation photos with the animal painted grey
in the same way. Numbers are mean ± SD over the five seeds.

![Background-only images](evidence/m4-shortcut-examples.jpg)

{shortcut_table(shortcut)}

Share of the five-scene background-only images called Egyptian Mau, by scene
(all seeds pooled):

{scene_table(shortcut)}

![Shortcut](evidence/m4-shortcut.png)
"""
    text += f"\n{include('m4-val-interpretation.md')}\n"
    if decision:
        text += f"""
### Runs taken forward (written before testing)

By the fixed rule ({decision["rule"]}): **{decision["chosen"]["inpaint"]}** for
inpainting and **{decision["chosen"]["outpaint"]}** for outpainting, recorded
at {decision["recorded_utc"]} in `evidence/m4-decision.json` with hashes of every
Meeting 4 validation file.
"""
    if args.stage == "final":
        chosen = list(decision["chosen"].values())
        test = {n: read_run(n, "test") for n in (*BASELINES, *chosen)}
        write_csv(test, EVIDENCE / "m4-test-metrics.csv")
        overview_plot(test, EVIDENCE / "m4-test-overview.png", "test")
        lines = []
        for c in chosen:
            for b in ("m1-oversample", "m2-base", "m3-strength-0.9"):
                d = paired(test[c], test[b], METRICS[0])
                f = paired(test[c], test[b], METRICS[1])
                lines.append(
                    f"- **{c}** versus **{b}**: Mau recall "
                    f"{statistics.mean(d):+.1f} pp "
                    f"(paired SD {statistics.stdev(d):.1f}; higher/equal/lower in "
                    f"{sum(x > 0 for x in d)}/{sum(x == 0 for x in d)}/"
                    f"{sum(x < 0 for x in d)} seeds); macro-F1 "
                    f"{statistics.mean(f):+.2f} pp."
                )
        text += f"""
## Test — chosen runs against Meetings 1–3

{seed_table(test)}

{summary_table(test, "test")}

![Test](evidence/m4-test-overview.png)

Paired by training seed (one test Mau photo = 3.3 pp):

{chr(10).join(lines)}

{include("m4-test-observations.md")}
Test results are a final measurement; the validation decisions remain unchanged.
"""
    write_section(text)
    print(f"Meeting 4 report written ({args.stage}); runs: {', '.join(names)}")


if __name__ == "__main__":
    main()

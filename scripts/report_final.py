"""Final comparison: the test results of every run chosen in Meetings 1-4.

    python scripts/report_final.py

No new test is run: every number comes from runs/<name>/test-results.json,
runs/<name>/results.json, the per-seed metrics and the pool manifests. Writes the
"# Final Comparison" section at the end of EXPERIMENTS.md, evidence/final-*.png
and evidence/final-test.csv. Hand-written text: evidence/final-*.md.
"""

import csv
import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
MARKER = "\n# Final Comparison"
RECALL, F1 = "egyptian_mau_recall", "macro_f1"
BREEDS = [
    "Abyssinian",
    "Bengal",
    "Birman",
    "Bombay",
    "Egyptian Mau",
    "Ragdoll",
    "Russian Blue",
    "Siamese",
]
MAU = BREEDS.index("Egyptian Mau")

# (meeting, run, label, pool or None) — the runs each meeting chose and tested
TESTED = [
    (1, "m1-real", "real only", None),
    (1, "m1-oversample", "oversampling", None),
    (1, "m1-augment-strong", "augmentation ±25°", None),
    (2, "m2-base", "text-to-image", "m2-base"),
    (3, "m3-strength-0.9", "img2img 0.9", "m3-strength-0.9"),
    (3, "m3-ip-0.3", "IP-Adapter 0.3", "m3-ip-0.3"),
    (4, "m4-background-one", "inpainting, one scene", "m4-background-one"),
    (4, "m4-outpaint-1.25", "outpainting 1.25", "m4-outpaint-1.25"),
]
REFERENCES = ("m1-oversample", "m1-augment-strong")
COLOURS = {1: "#7f7f7f", 2: "#d62728", 3: "#1f77b4", 4: "#2ca02c"}

# Visibly failed images, judged by eye (see each meeting's observations): blocked,
# or not acceptable as a realistic photo of an Egyptian Mau (stripes, leopard /
# serval / Bengal look, broken anatomy, an extra cat, a frame or picture).
VISUAL_FAILURES = {
    "m2-base": (14, 24, "contact sheet"),
    "m3-strength-0.9": (11, 24, "contact sheet"),
    "m3-ip-0.3": (11, 24, "contact sheet"),
    "m4-background-one": (35, 110, "all 110"),
    "m4-outpaint-1.25": (41, 110, "all 110"),
}
EXTRA_DOWNLOAD = {
    "m2-base": "SD 1.5, ≈ 3 GB",
    "m3-strength-0.9": "SD 1.5 (same)",
    "m3-ip-0.3": "SD 1.5 + IP-Adapter, ≈ 3 GB more",
    "m4-background-one": "SD 1.5 inpainting, ≈ 2 GB",
    "m4-outpaint-1.25": "SD 1.5 inpainting (same)",
}


def seeds(run, split):
    name = "results.json" if split == "val" else "test-results.json"
    rows = json.loads((ROOT / "runs" / run / name).read_text())["seeds"]
    assert sorted(r["seed"] for r in rows) == list(range(5)), run
    return sorted(rows, key=lambda r: r["seed"])


def mean(rows, key):
    return statistics.mean(r[key] for r in rows)


def sd(rows, key):
    return statistics.stdev(r[key] for r in rows)


def diffs(a, b, key):
    return [100 * (x[key] - y[key]) for x, y in zip(a, b, strict=True)]


def delta_cell(d):
    return (
        f"{statistics.mean(d):+.1f} [{min(d):+.1f}, {max(d):+.1f}] "
        f"({sum(x > 0 for x in d)}/{sum(x == 0 for x in d)}/{sum(x < 0 for x in d)})"
    )


def false_mau(run):
    total = []
    for s in range(5):
        path = ROOT / "runs" / run / f"seed-{s}" / "test-metrics.json"
        m = json.loads(path.read_text())["confusion"]
        total.append(sum(m[i][MAU] for i in range(len(BREEDS)) if i != MAU))
    return statistics.mean(total)


def manifest(pool):
    records = {}
    path = ROOT / "pools" / pool / "manifest.jsonl"
    for line in path.read_text().splitlines():
        if line:
            r = json.loads(line)
            records[r["sample_id"]] = r
    return list(records.values())


def result_table(test):
    lines = [
        "| Meeting | Method (run) | Test Mau recall | Test macro-F1 | "
        "Δ recall vs oversampling, pp: mean [seed min, max] (+/=/−) | "
        "Δ recall vs augmentation, pp | Δ macro-F1 vs oversampling, pp | "
        "Other breeds→Mau per model |",
        "| :-: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    over = test["m1-oversample"]
    for meeting, run, label, _ in TESTED:
        rows = test[run]
        cells = [
            "–" if run == ref else delta_cell(diffs(rows, test[ref], RECALL))
            for ref in REFERENCES
        ]
        f1 = "–" if run == "m1-oversample" else delta_cell(diffs(rows, over, F1))
        lines.append(
            f"| {meeting} | {label} (`{run}`) | {mean(rows, RECALL):.3f} ± "
            f"{sd(rows, RECALL):.3f} | {mean(rows, F1):.3f} ± {sd(rows, F1):.3f} | "
            f"{cells[0]} | {cells[1]} | {f1} | {false_mau(run):.1f} |"
        )
    return "\n".join(lines)


def ranks(values):
    order = sorted(values, key=lambda k: -values[k])
    out = {}
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i : j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(a, b):
    keys = list(a)
    ra, rb = ranks(a), ranks(b)
    ma, mb = statistics.mean(ra.values()), statistics.mean(rb.values())
    num = sum((ra[k] - ma) * (rb[k] - mb) for k in keys)
    den = (
        sum((ra[k] - ma) ** 2 for k in keys) * sum((rb[k] - mb) ** 2 for k in keys)
    ) ** 0.5
    return num / den


def rank_table(val, test):
    v = {run: mean(val[run], RECALL) for _, run, _, _ in TESTED}
    t = {run: mean(test[run], RECALL) for _, run, _, _ in TESTED}
    rv, rt = ranks(v), ranks(t)
    lines = [
        "| Method | Val Mau recall | Val rank | Test Mau recall | Test rank | "
        "Test − val, pp |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for _, run, label, _ in sorted(TESTED, key=lambda x: rt[x[1]]):
        lines.append(
            f"| {label} | {v[run]:.3f} | {rv[run]:g} | {t[run]:.3f} | {rt[run]:g} | "
            f"{100 * (t[run] - v[run]):+.1f} |"
        )
    return "\n".join(lines), spearman(v, t)


def cost_table():
    lines = [
        "| Method | Generation time per 110 images, min | s per usable image | "
        "Peak GPU memory, GB | Safety-blocked | Visibly failed (by eye) | "
        "Extra model download |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for _, run, label, pool in TESTED:
        if pool is None:
            lines.append(f"| {label} | 0 | – | – | – | – | – |")
            continue
        rs = manifest(pool)
        seconds = sum(r["seconds"] for r in rs)
        ok = sum(r["status"] == "ok" for r in rs)
        blocked = sum(r["status"] == "safety_blocked" for r in rs)
        vram = max(r["peak_vram_mb"] or 0 for r in rs) / 1024
        bad, n, where = VISUAL_FAILURES[pool]
        lines.append(
            f"| {label} | {seconds / 60:.1f} | {seconds / ok:.1f} | {vram:.1f} | "
            f"{blocked} / {len(rs)} ({100 * blocked / len(rs):.1f} %) | "
            f"≈ {bad} / {n} ({100 * bad / n:.0f} %, {where}) | "
            f"{EXTRA_DOWNLOAD[pool]} |"
        )
    return "\n".join(lines)


def project_cost():
    pools = sorted(p.parent.name for p in (ROOT / "pools").glob("*/manifest.jsonl"))
    rs = [r for p in pools for r in manifest(p)]
    seconds = sum(r["seconds"] for r in rs)
    blocked = sum(r["status"] == "safety_blocked" for r in rs)
    train = []
    for path in (ROOT / "runs").glob("*/seed-*/run.json"):
        record = json.loads(path.read_text())
        if "seconds" in record:
            train.append(record["seconds"])
    return len(pools), len(rs), seconds / 3600, blocked, statistics.mean(train)


def delta_plot(test, path):
    runs = [(m, r, label) for m, r, label, _ in TESTED if r not in REFERENCES]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), layout="constrained", sharey=True)
    panels = [
        ("m1-oversample", RECALL, "Δ Mau recall vs oversampling, pp"),
        ("m1-augment-strong", RECALL, "Δ Mau recall vs augmentation ±25°, pp"),
        ("m1-oversample", F1, "Δ macro-F1 vs oversampling, pp"),
    ]
    for ax, (ref, key, title) in zip(axes, panels, strict=True):
        for y, (meeting, run, _) in enumerate(runs):
            d = diffs(test[run], test[ref], key)
            ax.scatter(d, [y] * 5, color=COLOURS[meeting], alpha=0.5, s=28)
            ax.errorbar(
                statistics.mean(d),
                y,
                xerr=statistics.stdev(d),
                fmt="D",
                color=COLOURS[meeting],
                mec="black",
                ms=7,
                capsize=3,
            )
        ax.axvline(0, color="black", lw=1)
        if key == RECALL:
            for x in (-3.33, 3.33):
                ax.axvline(x, color="grey", ls=":", lw=1)
        ax.set_yticks(range(len(runs)), [f"M{m}  {label}" for m, _, label in runs])
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", alpha=0.25)
    axes[0].invert_yaxis()  # shared y: invert once
    fig.suptitle(
        "TEST, paired by training seed: dots = seeds, diamonds = mean ± SD "
        "(dotted: ± one test Mau photo)"
    )
    fig.savefig(path, dpi=150)
    plt.close(fig)


def overview_plot(val, test, path):
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained", sharey=True)
    for ax, key, name in zip(
        axes, (RECALL, F1), ("Egyptian Mau recall", "Macro-F1"), strict=True
    ):
        for y, (meeting, run, _, _) in enumerate(TESTED):
            t = [r[key] for r in test[run]]
            ax.scatter(t, [y] * 5, color=COLOURS[meeting], alpha=0.45, s=22)
            ax.errorbar(
                statistics.mean(t),
                y,
                xerr=statistics.stdev(t),
                fmt="D",
                color=COLOURS[meeting],
                mec="black",
                ms=7,
                capsize=3,
                label="test" if y == 0 else None,
            )
            ax.scatter(
                mean(val[run], key),
                y - 0.3,
                marker="v",
                color="white",
                edgecolor=COLOURS[meeting],
                s=45,
                label="validation mean" if y == 0 else None,
                zorder=3,
            )
        ax.axvline(mean(test["m1-oversample"], key), color="grey", ls="--", lw=1)
        ax.set_yticks(
            range(len(TESTED)), [f"M{m}  {label}" for m, _, label, _ in TESTED]
        )
        ax.set_xlabel(name)
        ax.grid(axis="x", alpha=0.25)
    axes[0].invert_yaxis()  # shared y: invert once
    axes[0].legend(loc="lower right", fontsize=8)
    fig.suptitle(
        "Every chosen run on TEST (dots: seeds; diamond: mean ± SD; dashed: "
        "oversampling) with its validation mean (▽)"
    )
    fig.savefig(path, dpi=150)
    plt.close(fig)


def write_csv(val, test, path):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["meeting", "run", "split", "seed", RECALL, F1, "accuracy"])
        for meeting, run, _, _ in TESTED:
            for split, data in (("val", val), ("test", test)):
                for r in data[run]:
                    writer.writerow(
                        [meeting, run, split, r["seed"], r[RECALL], r[F1], r["accuracy"]]
                    )


def include(name):
    path = EVIDENCE / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def main():
    val = {run: seeds(run, "val") for _, run, _, _ in TESTED}
    test = {run: seeds(run, "test") for _, run, _, _ in TESTED}
    delta_plot(test, EVIDENCE / "final-deltas.png")
    overview_plot(val, test, EVIDENCE / "final-overview.png")
    write_csv(val, test, EVIDENCE / "final-test.csv")
    ranking, rho = rank_table(val, test)
    n_pools, n_images, hours, blocked, train_s = project_cost()

    text = f"""
# Final Comparison

Every run below was chosen on validation in its own meeting and tested once at
the end of that meeting; no new test was run for this comparison
([scripts/report_final.py](scripts/report_final.py), per-seed values in
`evidence/final-test.csv`). Each method trains five models (seeds 0–4) on the
same real photos plus 55 Egyptian Mau examples made by that method.
Differences are paired by training seed. One test Mau photo is 3.3 pp of
recall, and five seeds measure training randomness only, not uncertainty over
new photos.

## Results on test

{result_table(test)}

"[seed min, max]" is the smallest and largest of the five per-seed differences;
(+/=/−) counts the seeds in which the method is higher, equal or lower.

![Every chosen run](evidence/final-overview.png)

![Paired differences](evidence/final-deltas.png)

## Did the validation ranking hold?

{ranking}

Spearman rank correlation between validation and test Mau recall over the
eight methods: **{rho:.2f}** (tied values share a rank).

## Cost

{cost_table()}

Generation times are measured on an RTX 4060 Laptop GPU (8 GB) and come from
the manifests (sum of the per-image times, without loading the model).
"Safety-blocked" counts come from the manifests. "Visibly failed" counts are by
eye and approximate. They mean blocked images, or images that do not pass as a
realistic photo of an Egyptian Mau: stripes instead of spots, a leopard, serval
or Bengal look, broken anatomy, an extra cat, or the photo shown as a picture in
a frame. For Meetings 2–3 only the 24 images of the contact sheet are kept, so
those shares are uncertain by about ±10 pp. For Meeting 4 all 110 images were
checked. Training costs the same for every method (on average {train_s:.0f} s per
seed, five seeds per run).

The whole project generated {n_images} images in {n_pools} pools, in
{hours:.1f} GPU hours, of which {blocked} ({100 * blocked / n_images:.1f} %) were
safety-blocked.

{include("final-interpretation.md")}
## Reproduce

```bash
# environment used for every number: see protocol.md and requirements-runtime.txt
export SYNTHDATA_DATA_DIR=<folder with oxford-iiit-pet/>   # or: uv run synth-data
python scripts/train_baselines.py && python scripts/report.py      # Meeting 1
python scripts/run_m2.py && python scripts/report_m2.py validation   # Meeting 2
python scripts/run_m3.py && python scripts/closeness.py \\
    && python scripts/report_m3.py validation                        # Meeting 3
python scripts/run_m4.py && python scripts/m4_checks.py cat \\
    && python scripts/m4_checks.py probe \\
    && python scripts/report_m4.py validation                        # Meeting 4
python -m synthdata.test --run <chosen run>     # once per chosen run, then
python scripts/report_m2.py final  # (likewise report_m3.py / report_m4.py final)
python scripts/report_final.py && python scripts/summary.py          # this section
uv run --no-project --with markdown python scripts/report_pdf.py     # REPORT.pdf
```

Generated images are not committed (only manifests and contact sheets).
Generating a pool again with the same command reproduces it image for image
(fixed seeds and model revisions); the report scripts that draw example sheets
need those images.

The decision files (`evidence/*decision*.json`) contain the hashes of the
validation results they were based on; the `final` stages refuse to run if a
validation file changed after the decision.
"""
    path = ROOT / "EXPERIMENTS.md"
    head = path.read_text(encoding="utf-8").split(MARKER)[0].rstrip("\n")
    path.write_text(head + "\n" + text, encoding="utf-8")
    print(f"Final comparison written; Spearman rho = {rho:.2f}")


if __name__ == "__main__":
    main()

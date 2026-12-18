"""Meeting 4: generate every pool fixed in protocol-m4.md, then train on each.

    python scripts/run_m4.py            # generate + train everything missing
    python scripts/run_m4.py --only-generate

Finished images and trained runs are skipped on reruns.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCENES = [
    "a photo of an Egyptian Mau cat on a beige fabric sofa in a living room",
    "a photo of an Egyptian Mau cat on a wooden kitchen floor",
    "a photo of an Egyptian Mau cat outdoors on green grass in a garden",
    "a photo of an Egyptian Mau cat on a bed with white sheets in a bedroom",
    "a photo of an Egyptian Mau cat on a sunny windowsill next to a window",
]
OUTPAINT_PROMPT = (
    "a wide photo of an Egyptian Mau cat and its surroundings, natural light"
)
SCALES = (1.25, 1.5, 2.0)

# name: (prompts, extra synth-generate options, tags)
POOLS = {
    "m4-background-one": (
        SCENES[:1],
        ["--mode", "inpaint"],
        {"mode": "inpaint", "backgrounds": 1},
    ),
    "m4-backgrounds": (
        SCENES,
        ["--mode", "inpaint"],
        {"mode": "inpaint", "backgrounds": len(SCENES)},
    ),
    **{
        f"m4-outpaint-{s}": (
            [OUTPAINT_PROMPT],
            ["--mode", "outpaint", "--outpaint-scale", str(s)],
            {"mode": "outpaint", "scale": s},
        )
        for s in SCALES
    },
}


def run(*args):
    print(">>", " ".join(args), flush=True)
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only-generate", action="store_true")
    parser.add_argument("--pools", nargs="+", default=list(POOLS))
    args = parser.parse_args()
    os.environ.setdefault("OMP_NUM_THREADS", "4")
    os.environ.setdefault("MKL_NUM_THREADS", "4")
    for name in args.pools:
        prompts, options, _ = POOLS[name]
        prompt_args = [part for p in prompts for part in ("--prompt", p)]
        run("-m", "synthdata.generate", "--name", name, *prompt_args, *options)
    if args.only_generate:
        return
    for name in args.pools:
        if (ROOT / "runs" / name / "results.json").exists():
            print(f"{name}: already trained", flush=True)
            continue
        tags = [
            part for k, v in POOLS[name][2].items() for part in ("--tag", f"{k}={v}")
        ]
        run(
            "-m",
            "synthdata.train",
            "--name",
            name,
            "--method",
            "synthetic",
            "--pool",
            name,
            *tags,
        )


if __name__ == "__main__":
    main()

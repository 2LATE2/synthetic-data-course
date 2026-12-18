# Meeting 4 protocol — fixed before generating any image

Author: Mikołaj Zwiefka

Question: if the real cat is kept pixel for pixel and only its surroundings are
generated (inpainting) or extended (outpainting), does the classifier gain as
much as from the new cats of Meetings 2–3? Does one shared background become a
shortcut?

## Fixed for every pool

- `synth-generate` with the SD 1.5 inpainting model the starter pins, its
  defaults (30 steps, guidance 7.5, DPM-Solver), 110 images per pool, seeds
  1000–1109. Only the Egyptian Mau **training** photos are sources.
- Inpainting starts from 14 photos (the starter skips `Egyptian_Mau_165`, whose
  annotation marks no cat); image *i* uses photo *i* mod 14. The Oxford-IIIT Pet
  trimap decides what may be repainted (background and fur edge); the cat's pixels
  are pasted back afterwards.
- Outpainting starts from all 15 photos; image *i* uses photo *i* mod 15 and the
  original photo is pasted back into the centre.
- Classifier training unchanged: `synth-train --method synthetic`, 5 seeds,
  55 images drawn per seed (spread evenly over source photos).

## Pools

| Pool | Mode | Setting | Prompts |
| --- | --- | --- | --- |
| `m4-background-one` | inpaint | one scene | S1 only |
| `m4-backgrounds` | inpaint | five scenes | S1–S5 in turn |
| `m4-outpaint-1.25` | outpaint | scale 1.25 | O |
| `m4-outpaint-1.5` | outpaint | scale 1.5 | O |
| `m4-outpaint-2.0` | outpaint | scale 2.0 | O |

Scene prompts (they describe the whole photo, cat and surroundings):

- S1 `a photo of an Egyptian Mau cat on a beige fabric sofa in a living room`
- S2 `a photo of an Egyptian Mau cat on a wooden kitchen floor`
- S3 `a photo of an Egyptian Mau cat outdoors on green grass in a garden`
- S4 `a photo of an Egyptian Mau cat on a bed with white sheets in a bedroom`
- S5 `a photo of an Egyptian Mau cat on a sunny windowsill next to a window`

Five scenes, because 5 and 14 have no common divisor: every source photo gets
every scene. Outpainting prompt O, identical at every scale so that only the
scale changes: `a wide photo of an Egyptian Mau cat and its surroundings,
natural light`.

Runs are tagged `--tag mode=inpaint --tag backgrounds=1` / `backgrounds=5`, or
`--tag mode=outpaint --tag scale=1.5`. No pool or image is deleted.

## Checks and shortcut test (descriptive, not used for choosing)

- **Cat unchanged:** for every usable inpainted image, the mean absolute pixel
  difference to the source photo inside the cat region of the trimap; for
  outpainted images, inside the pasted-back photo.
- **Failure types** (coat fills the background, a second cat, the photo becomes a
  picture or sits in a frame, safety-blocked) are counted by eye on the contact
  sheets and on a sheet of all 110 images of every pool.
- **Shortcut on validation:** the number of the 140 non-Mau validation photos
  called Egyptian Mau per model, one background compared with five.
- **Shortcut probe:** every usable inpainted image of `m4-background-one` and
  `m4-backgrounds` with the cat region (trimap, slightly enlarged) painted
  uniform grey, so only the generated background is left. Every seed of every
  Meeting 4 run classifies these "background only" images; the share called
  Egyptian Mau is reported. Outpainting models, which never saw the generated
  scenes, are the control. A model that calls an empty sofa "Egyptian Mau" has
  learnt the background.

## Decision rule (validation only)

- Best inpainted run (of the two) and best outpainted run (of the three): the
  highest mean validation Egyptian Mau recall; ties: mean macro-F1; then
  `m4-backgrounds` and `m4-outpaint-1.5`.
- The choices and their interpretation are written before `synth-test`.
- Only the two chosen runs are tested and compared with the test results of
  Meetings 1–3 (`m1-real`, `m1-oversample`, `m1-augment-strong`, `m2-base`,
  `m3-strength-0.9`, `m3-ip-0.3`).
- Five seeds measure training randomness only; no significance claims.

## Added after the first validation results (before choosing or testing)

The probe without a reference level was hard to read: even outpainting models
called many background-only images Egyptian Mau. Two controls were added; they
do not change the pools, the runs or the decision rule.

- **Reference model:** `m4-ref-oversample`, the `m1-oversample` recipe trained
  again (its `model.pt` files were not kept). Its validation results are
  identical to `m1-oversample` seed by seed, so it stands in for a model that
  never saw a generated image.
- **Real backgrounds:** the 160 validation photos (all eight breeds) with the
  annotated animal painted grey in the same way. Used only for this probe,
  never for training or choosing.

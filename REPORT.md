# Synthetic Data for an Under-Represented Cat Breed — Technical Report

**Mikołaj Zwiefka** · Synthetic Data Generation with Diffusion Models · December 2026

## 1. Question and setup

*Can images made by diffusion models improve recognition of Egyptian Mau, an
under-represented cat breed, without harming the other seven breeds?*

An EfficientNet-B0 (ImageNet weights, 8 epochs) classifies eight cat breeds of
Oxford-IIIT Pet. Each breed has 70 training photos, except Egyptian Mau, which
has 15. Every method adds exactly **55 Egyptian Mau examples**, and only the way
they are made changes. Each method trains 5 models (seeds 0–4; a seed also
fixes which 55 images are drawn from a 110-image pool). The main metric is
**Egyptian Mau recall**, with **macro-F1** over all eight breeds as a guardrail
against harming the others. Validation (20 photos per breed) is used to choose,
and the choice is written down with hashes of the validation files. Only the
chosen runs are evaluated on test (30 photos per breed), once, at the end of each
meeting. One test Mau photo is 3.3 pp of recall. The plans and decision rules
were fixed before generating (`protocol*.md`).

| Meeting | Method | How the 55 Mau examples are made | Settings explored |
| :-: | --- | --- | --- |
| 1 | oversampling / augmentation | repeats / random transforms of the 15 photos | rotation ±10° vs ±25° |
| 2 | text-to-image (SD 1.5) | new images from 4 prompts | guidance 2 / 7.5 / 15, steps 10 / 30, 1 vs 4 prompts |
| 3 | img2img, IP-Adapter | a training photo as starting point / as reference | strength 0.3–0.9, scale 0.3–1.0 |
| 4 | inpainting, outpainting | the real cat kept, new background / new border | 1 vs 5 scenes, zoom-out 1.25–2.0 |

## 2. Results

**Test results of every chosen run** (mean ± SD over 5 seeds; differences paired
by seed, as mean [smallest, largest seed] and seeds higher/equal/lower):

| Method (run) | Mau recall | Macro-F1 | Δ recall vs oversampling, pp | Δ recall vs augmentation, pp | Generation, min / 110 img |
| --- | ---: | ---: | ---: | ---: | ---: |
| real only | 0.507 ± 0.080 | 0.858 ± 0.009 | −18.7 [−26.7, −6.7] 0/0/5 | −14.7 [−23.3, −3.3] 0/0/5 | – |
| oversampling | 0.693 ± 0.015 | 0.880 ± 0.009 | – | +4.0 [0.0, +6.7] 4/1/0 | 0 |
| augmentation ±25° | 0.653 ± 0.038 | 0.873 ± 0.013 | −4.0 [−6.7, 0.0] 0/1/4 | – | 0 |
| **text-to-image** (`m2-base`) | 0.747 ± 0.030 | **0.893 ± 0.007** | **+5.3 [+3.3, +13.3] 5/0/0** | +9.3 [+3.3, +20.0] 5/0/0 | 7.7 |
| **img2img 0.9** | **0.767 ± 0.041** | 0.891 ± 0.011 | +7.3 [0.0, +10.0] 4/1/0 | +11.3 [+3.3, +16.7] 5/0/0 | 7.3 |
| IP-Adapter 0.3 | 0.753 ± 0.045 | 0.890 ± 0.011 | +6.0 [0.0, +10.0] 4/1/0 | +10.0 [+3.3, +16.7] 5/0/0 | 7.9 |
| inpainting, 1 scene | 0.733 ± 0.033 | 0.886 ± 0.009 | +4.0 [0.0, +6.7] 4/1/0 | +8.0 [0.0, +13.3] 4/1/0 | 8.1 |
| outpainting 1.25 | 0.667 ± 0.047 | 0.875 ± 0.015 | −2.7 [−6.7, +3.3] 1/0/4 | +1.3 [−3.3, +6.7] 2/2/1 | 8.2 |

![Every chosen run on test with its validation mean](evidence/final-overview.png)

**Validation vs test.** The ranking held where effects were large: methods that
draw new cats > inpainting > classical fixes and outpainting > real only (rank
correlation 0.88). The runs chosen as the *best of several pools* lost 4–6 pp
on test (text-to-image 0.81 → 0.75, img2img 0.9 0.81 → 0.77). That is the winner's
curse of picking a maximum on 20 validation Mau photos. Unselected runs gained
2–3 pp, and oversampling and augmentation swapped places (a 1 pp validation
difference). Differences between the generative methods (≤ 2 pp, under one test
photo) did not replicate and should not be ranked.

## 3. What mattered

**Generation settings (Meeting 2).** Only *guidance 15* clearly hurt (−5 pp
validation recall, lower in 4/5 seeds). It produces over-saturated,
illustration-like cats with exaggerated spots. One simple prompt cost −3 pp
(the same pose and background over and over). Guidance 2 and 10 steps changed
nothing; 10 steps is three times cheaper. Realism and variety matter more than
any single setting.

**How close to the real photos (Meeting 3).** Closer is not better. img2img at
strength 0.3 (feature similarity 0.86 to its source, more than the 0.67 between
two real Mau photos) behaves like oversampling, copying even watermarks and
collars. Recall rises with strength up to 0.9 (similarity 0.55), which matches
text-to-image (0.49). The useful images are about as far from the 15 training
photos as another real Mau is, or further, as long as they look photographic.

**New cats or new backgrounds (Meeting 4).** Inpainting and outpainting keep the
real cat exactly (0 changed pixels, checked automatically) and change only its
surroundings. Outpainting equals oversampling at 1.25–1.5 and is worse at 2.0. In
about 40 % of the images the studio photos turn into framed pictures. Inpainting
gains +4 pp, but it makes the most Bengals look like Mau, and it creates a
**shortcut**. With the cat painted grey, the one-scene model calls 75 % of empty
generated sofas "Egyptian Mau", against 18 % for a model that never saw
generated images and 30 % of empty gardens. Five scenes generalise the shortcut
("generated background → Mau", 65–73 % for every scene) instead of removing it.
On real photos with the animal greyed out it transfers partly (10 % vs 4 %).
**The classifier needs new cats, not new backgrounds.**

![Shortcut probe and false Mau predictions](evidence/m4-shortcut.png)

**Where the gain comes from.** Every method leaves about 4 of 30 test Mau photos
called Bengal. The new-cat methods mainly reduce Mau → Russian Blue (1.4–2.2
per model, against 3.6 for oversampling). The most common generation failures
(stripes instead of spots, leopard or serval look) belong to exactly the
neighbouring breeds.

## 4. Cost

| Method | GPU time / 110 images (RTX 4060 Laptop) | Peak GPU memory | Safety-blocked | Visibly failed (by eye) |
| --- | ---: | ---: | ---: | ---: |
| text-to-image | 7.7 min (2.9 min with 10 steps) | 3.2 GB | 0.9 % | ≈ 58 % (24 checked) |
| img2img 0.9 | 7.3 min | 3.2 GB | 0 % | ≈ 46 % (24 checked) |
| IP-Adapter 0.3 | 7.9 min | 4.4 GB | 0 % | ≈ 46 % (24 checked) |
| inpainting, 1 scene | 8.1 min | 3.2 GB | 5.5 % | ≈ 32 % (110 checked) |
| outpainting 1.25 | 8.2 min | 3.2 GB | 2.7 % | ≈ 37 % (110 checked) |

Each model needs a one-off download of 2–3 GB, and training is the same for all
methods (≈ 26 s per seed). The whole project generated 1,980 images in 2.1 GPU
hours, and 1.3 % were safety-blocked. "Visibly failed" means not acceptable as a
realistic photo of an Egyptian Mau. The flawed images still helped.

## 5. Recommendation

| Layer | Text-to-image (`m2-base`) against oversampling, test |
| --- | --- |
| Result | +5.3 pp Egyptian Mau recall (+9.3 pp against augmentation) and +1.3 pp macro-F1. |
| Uncertainty | Seed by seed, +3.3 to +13.3 pp, positive in 5/5 seeds, and the same direction on validation. The size (≈ 1–2 test photos per model) is uncertain, and the three new-cat methods cannot be ranked against each other. |
| Trade-off | No breed loses more than about one test photo, and macro-F1 rises. Cost: ≈ 8 GPU-minutes per 110 images, a 3 GB download, 1 % blocked and about half imperfect images. Bengal stays the main confusion. |
| Decision | **Use** synthetic data that shows *new cats*: text-to-image (simplest, needs no photos) or img2img at high strength. **Reject** outpainting, and do not use inpainting for this goal (smaller gain, background shortcut). |

**Revise next:** filter wrong coats (stripes, rosettes) out of the pool, generate
with 10 steps, and confirm the gain on a larger test set or on repeated splits.

**Limitations.** The test sets are small (30 Mau photos), and five seeds
measure only training randomness. There is one split, one classifier and one
breed. Failure shares are counted by eye. The controls of the shortcut probe
were added after the first Meeting 4 results (documented; no decision depended
on them). Results were measured with the installed CUDA 13 PyTorch, not
`uv.lock` (versions in `requirements-runtime.txt`). Everything is reproducible
from the repository: commands are in `EXPERIMENTS.md` ("Reproduce"), and the
per-seed values are in `runs/` and `evidence/final-test.csv`.

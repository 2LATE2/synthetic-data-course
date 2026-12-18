### What the validation results show (written before testing)

- **Editing the training photos helps less than generating new cats.** Every
  Meeting 4 run is below `m2-base` in every seed (−10 to −18 pp Mau recall,
  0/0/5 seeds for each of the five runs), and below the best run of each Meeting 3
  mode. Mau recall is 0.71 for both inpainted pools and 0.67 / 0.66 / 0.63 for
  outpainting at 1.25 / 1.5 / 2.0, against 0.67 for oversampling and 0.81 for
  `m2-base` and `m3-strength-0.9`. Macro-F1 (0.876–0.888) is the lowest of all
  synthetic methods and at the level of oversampling (0.883) or below.
- **Outpainting is oversampling with a new border.** At 1.25 and 1.5 the result
  equals oversampling (0.67 and 0.66 against 0.67, macro-F1 0.888 / 0.886
  against 0.883). The cat and its own surroundings stay as they were, and the
  classifier sees the same 15 photos again. At 2.0 recall drops further (0.63, the
  lowest Meeting 4 run, lower than at 1.25 in 4 of 5 seeds): the cat shrinks to a
  quarter of its area, and the frames, boxes and stages fill most of the image.
- **Inpainting gains about 4 pp of recall over oversampling, paid for with
  Bengals.** Its models call 2.6 (one scene) and 3.2 (five scenes) of the
  140 non-Mau validation photos Egyptian Mau, against 1.2 for oversampling and 0.6
  for `m2-base`. *All* of these false Mau are Bengals. More Mau predictions in
  general move the Mau/Bengal boundary, but they do not teach the classifier
  where it is.
- **Why:** the classifier's errors are about the *cat*. Egyptian Mau are mistaken
  for Bengal or Russian Blue because of coat and colour (Meetings 1–3). Inpainting
  and outpainting keep the same 14–15 cats pixel for pixel, so the 55 added images
  show no new coats, poses or bodies. Meetings 2 and 3 added new cats and gained
  about +14 pp over oversampling on validation. **The classifier needs new cats,
  not new backgrounds.**
- **Shortcuts: yes, and they are visible.** On images where only the generated
  background is left, the reference model, which never saw a generated image,
  says "Egyptian Mau" for 18–19 %. The one-sofa model says it for **75 %** of
  empty sofas. By scene it is 77 % for sofa and 70 % for bed (both soft indoor
  fabrics), but only 30 % for garden grass. That is a scene-specific
  "sofa → Mau" shortcut, exactly the risk the assignment describes.
- **Five scenes do not remove the shortcut; they generalise it.** The five-scene
  model calls 65–73 % of every scene Mau, garden included. Instead of learning
  "sofa", it learnt "a generated SD-inpainting background" (smooth texture,
  pasted-cat edge, inpainting colours). Outpainting shows the same dose effect:
  21 % → 29 % → 57 % of the generated backgrounds are called Mau as the share of
  generated pixels per training image grows from 36 % (1.25) to 56 % (1.5) and
  75 % (2.0).
- **The shortcut transfers partly to real photos.** On the real validation
  photos with the animal painted grey, the reference model says Mau for 4 %. The
  inpainting models say it for 10 %, outpainting 2.0 for 13 %, and outpainting
  1.25 / 1.5 for 4 % (no change). This matches the validation numbers: the runs
  with more background shortcut also have more false Mau (inpainting), or lower
  recall where the cat becomes small (outpainting 2.0).
- **Limits of the probe.** The grey silhouette keeps the cat's outline, and about
  a fifth of the inpainted backgrounds contain spotted coat painted into the
  background. Both are Mau cues, which is why even the reference model is at
  18 %. All models classify the same images, so the *differences* between models
  measure what they learnt from the added images. With 5 seeds the per-model SD is
  13–21 pp, but the gap to the reference (40–55 pp) is far larger.
- **Spread.** Differences between the two inpainted runs, and between outpainting
  1.25 and 1.5, are within one validation photo on average (5 pp) and within the
  seed SD. The robust findings are the ones consistent in every seed: all
  Meeting 4 runs are below `m2-base`, and inpainting adds false Bengal→Mau.

**Choices** (fixed rule: highest mean validation Mau recall per mode; tie:
macro-F1). Inpainting is a tie at 0.71, and macro-F1 decides for
`m4-background-one` (0.881 against 0.876), even though its shortcut is the more
scene-specific one. The rule is kept as written. Outpainting: `m4-outpaint-1.25`
(0.67). Neither is better than oversampling on validation by more than one
photo. They are tested because the assignment asks for the best run of each mode.

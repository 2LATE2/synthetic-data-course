## Did the ranking hold? — explanation

The **structure** held: the three methods that draw new cats (text-to-image,
img2img 0.9, IP-Adapter 0.3) come first on both splits. They are followed by
inpainting, then the classical fixes and outpainting, and real data alone comes
last (rank correlation 0.88). The changes are all within about two test photos
per model:

- **The runs chosen as the best of several pools lose 4–6 pp on test**
  (text-to-image −6.3, img2img 0.9 −4.3). Picking the maximum of five noisy
  estimates, each based on only 20 validation Mau photos, is optimistic (the
  winner's curse). As a result, text-to-image drops from a shared first place to
  third. Runs that were not the winner of a sweep, or not selected at all
  (IP-Adapter 0.3, inpainting, oversampling, real only), gain 2–3 pp on test.
- **Oversampling and augmentation swap places** (0.67 vs 0.68 on validation,
  0.69 vs 0.65 on test). Strong augmentation was picked over mild by a 1 pp
  validation difference (one seed). On test it is lower than oversampling in
  4 of 5 seeds.
- **Validation correctly separated large effects** (real vs any added data;
  new cats vs repeated cats) and could not separate small ones (pools within a
  meeting, the three generative methods among themselves).

## Five questions

**1. Does any synthetic method beat oversampling and augmentation on test?**
Yes. Text-to-image is above oversampling in all five seeds (+5.3 pp, per-seed
+3.3 to +13.3, about 1.6 test Mau photos per model) and above augmentation in all
five (+9.3 pp). Its macro-F1 is higher in all five seeds as well (+1.3 pp), so
the other breeds are not harmed. img2img 0.9 (+7.3 pp, 4/1/0) and IP-Adapter
0.3 (+6.0 pp, 4/1/0) give the same picture, and every seed ranges from 0 to
+10 pp. Inpainting is smaller (+4.0 pp, 4/1/0). Outpainting does not beat
oversampling (−2.7 pp, 1/0/4). The gain is consistent but small in absolute
terms: 30 test photos and five seeds cannot rank the generative methods against
each other.

**2. Which generation setting mattered most in Meeting 2, and why?**
Guidance. Guidance 15 was the only setting that clearly hurt (−5 pp validation
Mau recall against the base, lower in 4 of 5 seeds). It makes images
over-saturated and high-contrast, with exaggerated spots, so they look more like
illustrations than photos. One simple prompt cost −3 pp (less variety in pose
and background). Guidance 2 and 10 steps changed nothing measurable. The useful
lesson is that realism and variety matter. 10 steps gave the same result as 30
at a third of the cost.

**3. How close to the real photos should synthetic images be?**
About as far from the 15 training photos as another real Egyptian Mau is, or
further, as long as they still look like photographs. Near copies (img2img
≤ 0.5, outpainting 1.25) behave like oversampling, because the classifier sees
the same 15 cats again. The most useful pools (text-to-image, img2img 0.9) have
the lowest similarity to the training photos (0.49–0.55, against 0.67 between
two real training photos).

**4. Does the classifier need new cats or new backgrounds?**
New cats. Inpainting and outpainting keep the real cat pixel for pixel and only
change the surroundings. Outpainting adds nothing over oversampling. Inpainting
adds less than the new-cat methods (+4.0 against +5.3 to +7.3 pp), and in exchange the
classifier learns the background: 75 % of empty generated sofas are called
Egyptian Mau, against 18 % for a model that never saw generated images, and
inpainting has the most Bengals called Mau on both splits. The remaining errors
are about the cat's coat (Mau vs Bengal and Russian Blue). The new-cat methods
reduced Mau→Russian Blue the most (1.4–2.2 test photos per model, against 2.6 for
inpainting, 3.6 for oversampling and 4.4 for outpainting).

**5. What does each method cost?**
On a laptop RTX 4060, any generative pool of 110 images takes 7–8 minutes plus
a one-off model download of 2–3 GB (10-step text-to-image: about 3 minutes).
Oversampling and augmentation cost nothing. 0–6 % of attempts are
safety-blocked: text-to-image 0.9 %, inpainting 5.5 %, mostly one photo whose
pose triggers the checker. Many images have visible defects: about half of the
text-to-image and img2img/IP-Adapter images (stripes, leopard or serval look,
odd anatomy) and about a third of the edited images (coat painted into the
background, frames). The flawed images still helped, but they are why Bengal
stays the main remaining confusion.

## Recommendation

| Layer | For this task |
| --- | --- |
| Result | Text-to-image (SD 1.5, four varied prompts, guidance 7.5) adds **+5.3 pp** test Mau recall over oversampling and **+9.3 pp** over augmentation, and +1.3 pp macro-F1. img2img 0.9 and IP-Adapter 0.3 are equivalent (+6 to +7 pp). |
| Uncertainty | Seed by seed, the gain over oversampling ranges from **+3.3 to +13.3 pp**, positive in 5/5 seeds. Validation showed the same direction (+14 pp), larger, because the pool was picked as the best of five. Differences between the generative methods (≤ 2 pp) are below one test photo. |
| Trade-off | Macro-F1 did not drop, and no breed lost more than about one test photo. Cost: ≈ 8 min of GPU time per 110 images (≈ 3 min with 10 steps), a 3 GB model, 1 % blocked images and roughly half visibly imperfect images. Bengal stays the main confusion (≈ 4 of 30 Mau per model, as with oversampling). |
| Decision | **Use** synthetic data, choosing a method that draws new cats: text-to-image is the simplest and needs no photos; img2img at high strength is an equal alternative. **Reject** outpainting, and **do not use** inpainting for this goal (smaller gain, background shortcut). Treat the size of the gain (≈ 1–2 test photos per model) as uncertain. |

**What I would revise next.** Filter the pool for wrong coats (stripes, rosettes)
before training, because the Mau/Bengal confusion did not improve. Use 10 steps
to cut the cost by three. Confirm the gain on a larger test set or with repeated
splits.

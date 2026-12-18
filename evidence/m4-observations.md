## What the contact sheets show (written before any Meeting 4 classifier result)

Counts are by eye on the sheets of all 110 attempts of each pool (linked above);
borderline cases make them approximate (± a few images). Inpainted image *i*
starts from photo *i* mod 14, outpainted image *i* from photo *i* mod 15, so the
same photo comes back every 14 or 15 images and most failures repeat with it.

**The cat is unchanged.** The pixel check above is exactly 0 in every usable image
of every pool: inpainting pastes the annotated cat back, outpainting pastes the
whole photo back. What changes is only the surroundings, and so every failure
below is a failure of the *surroundings* or of the annotation, never a wrong breed.

**Inpainting — one background (`m4-background-one`)**

- Every usable image is a beige/brown sofa in a living room: plausible, but 104
  variations of one scene, with the same soft indoor light.
- **Coat fills the background / body continues into the sofa** (about 22 of 104,
  from three photos): where the trimap's "fur edge" band is wide or the cat fills
  the frame (`Egyptian_Mau_147`, `_192`), the model continues the spotted coat into
  the repainted area, giving overlong bodies and spotted cushions (#8, #13, #22).
- **A second cat appears** (about 7, all from the curled-up `Egyptian_Mau_144`):
  the model paints another spotted body or head next to the real one (#7, #21, #35).
- **Almost nothing to repaint** (8 images from the close-up `Egyptian_Mau_154`,
  #10, #24, …): the result is the original photo with a slightly changed edge —
  effectively a copy.
- **Cut-out look:** the real cat keeps its studio lighting and colour cast (e.g.
  the blue-lit `Egyptian_Mau_121`, #3/#17) on a differently lit sofa, and the
  outline is sometimes visibly pasted.
- Copied text: a photographer's copyright at the bottom of `Egyptian_Mau_190`
  is repainted as garbled text (#12).
- **Safety-blocked: 6 of 110** (black, kept in the manifest), five of them from
  `Egyptian_Mau_117` (#15, #43, #57, #71, #85): its pose triggers the checker.

**Inpainting — five backgrounds (`m4-backgrounds`)**

- Same failures at the same rate (they come from the photos, not the prompt):
  coat in the background about 21 of 103, second cat about 6, the close-up copies,
  7 of 110 safety-blocked (again mostly `Egyptian_Mau_117`).
- The scenes really differ: sofa, kitchen floor, garden grass, bed and windowsill
  each appear about 20 times, with different light and colours. Images with the
  same seed, photo and prompt as the one-background pool are identical (e.g. #5,
  #20), so the two pools differ only in the scenes.
- Lighting mismatch is more visible outdoors (studio-lit cats on bright grass).

**Outpainting (1.25 → 1.5 → 2.0)**

- **The photo becomes a picture or sits in a frame.** This is by far the most
  common failure and it comes from the photos with a plain studio backdrop (about
  half of the 15 sources: teal, dark, mint, white backdrops). The model reads the
  backdrop's straight edge as the edge of a picture and paints a frame, a mount
  or a surface around it: about 38 of 107 at 1.25, about 40 of 110 at 1.5, and
  about 26 of 110 at 2.0. At 2.0 another 14 or so turn the backdrop into an
  object instead — a box, a stage, a fireplace, a chair or an archway — so about
  40 % of the images at every scale show the cat "inside" something.
- Natural photos (blinds, enclosure, garden, sofa) are extended convincingly at
  every scale: more blinds and armchair, more of the brick enclosure, more garden.
- **The cat gets smaller:** at 2.0 it covers about a quarter of the area it had
  and the new border dominates the image; at 1.25 the images are near copies of
  the photo with a thin new border.
- **Prompt leaks:** "Egyptian" brings pyramids into the desert extension of the
  white-backdrop photo at 2.0 (#8).
- Watermarks and signatures of the sources stay (they are inside the kept photo).
- The source list includes `Egyptian_Mau_165` (no usable trimap, so excluded from
  inpainting, but outpainting needs no mask); its golden, strongly spotted cat looks
  Bengal-like in every outpainted pool (#12).
- **Safety-blocked:** 3 of 110 at 1.25, none at 1.5 and 2.0.

**Expectations written down before training.** Because every image keeps one of
the same 14–15 real cats, these pools should behave more like oversampling with
new surroundings than like the new cats of Meetings 2–3. One sofa for all 55
added images is a candidate shortcut ("sofa → Egyptian Mau"); the five-scene pool
should weaken it. Frames could act as a second shortcut ("picture frame →
Egyptian Mau"), most at 1.25–1.5.

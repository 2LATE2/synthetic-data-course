### What the test results show

- **The test confirms the validation picture.** Inpainting with one background
  (`m4-background-one`) reaches test Mau recall 0.733 ± 0.033. That is +4.0 pp over
  oversampling (higher or equal in all 5 seeds, about 1.2 of the 30 test Mau photos
  per model) but below the generated-cat runs: −1.3 pp against `m2-base` and
  −3.3 pp against `m3-strength-0.9`. Macro-F1 (0.886) lies between oversampling
  (0.880) and the Meeting 2–3 runs (0.890–0.893).
- **Outpainting at 1.25 does not beat oversampling** (0.667 against 0.693, lower
  in 4 of 5 seeds; macro-F1 0.875 against 0.880). Its models call 4.4 of the
  30 test Mau per model Russian Blue, the most of any synthetic run (oversampling
  3.6, `m2-base` 2.0, `m3-strength-0.9` 1.4). A thin new border around the same
  15 photos adds nothing the classifier can use.
- **The price of inpainting shows on test, too.** Its models call 1.2 non-Mau
  test photos per model Egyptian Mau, all Bengals. That is the most of any run
  (oversampling 0.4, `m2-base` 0.4, `m3-strength-0.9` 0.6), so it is the only
  method whose macro-F1 gain over oversampling is smaller than its recall gain
  suggests. This fits the shortcut test: the added images teach "Mau-like
  surroundings" as well as the cat.
- **Remaining errors are the same as before:** about 4 of 30 test Mau per model
  are called Bengal for every method. Only new cats (Meetings 2–3) reduce the
  Russian Blue confusions (2.0 and 1.4 against 3.6 for oversampling); new
  backgrounds do not (2.6 for inpainting, 4.4 for outpainting).

**Answer to the meeting's question.** Keeping the real cat and changing only its
surroundings is safe in one sense: no wrong breed is ever drawn. But it helps
much less than new cats. Inpainting gains about +4 pp over oversampling on both
splits, and outpainting gains nothing. Meanwhile the classifier picks up the
generated backgrounds as a shortcut: "sofa → Mau" with one scene, and "generated
background → Mau" with five. For this task the classifier needs new examples of
the *cat*, which only the generative methods of Meetings 2–3 provided.

**Result carried forward:** best inpainted run `m4-background-one`, test Mau
recall 0.733 ± 0.033, macro-F1 0.886 ± 0.009; best outpainted run
`m4-outpaint-1.25`, 0.667 ± 0.047, macro-F1 0.875 ± 0.015. The best methods
overall are still `m3-strength-0.9` (0.767) and `m2-base` (0.747).

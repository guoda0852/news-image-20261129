# NOTES — news-image-20261129 (standard-library build)

## Why this rewrite exists

The previous version of `main.py` used Pillow. The bounty RULES say the
judging container is "standard library only: nothing is installed before
it runs", so Pillow is not available there and a Pillow build fails on
the server before it draws anything. This version is a from-scratch
rewrite that imports only `math`, `os`, `struct` and `zlib` — four
standard-library modules, nothing else. It was written without reading
the old Pillow code, and it shares no code with it.

## How the image is made, with no third-party code

- **PNG encoder, hand-written.** The canvas is a `bytearray` of
  1024 x 1024 x 3 bytes (8-bit RGB). Each scanline is prefixed with
  filter byte 0, the whole image is compressed with `zlib.compress`
  (level 9), and the file is assembled as signature + IHDR + IDAT +
  IEND chunks, each with a CRC32 from `zlib.crc32` packed by
  `struct.pack`. No image library is involved at any step.
- **Bitmap font, hand-designed.** A 5x7 font is defined in the file as
  7 rows of 5 bits per glyph, covering A–Z, 0–9 and common punctuation
  (space . , : ; - ' ! ? / % ( ) & + = " * [ ] |). `draw_text()`
  uppercases its input and stamps each set bit as a filled square at
  2x, 3x or 7x scale. There is no font file and no text rasteriser.
- **Drawing primitives, hand-written.** `fill_rect`, `draw_rect`,
  Bresenham `draw_line`, `fill_circle` (scanlines via `math.sqrt`)
  and `draw_circle` (parametric, via `math.cos`/`math.sin`) are all in
  the file. The six card icons — ballot box, two overlapping circles,
  starburst, shield with star, envelope, ship — are built only from
  those primitives.
- **Layout.** Newspaper front page: red top rule, date line, big
  masthead ("WORLD NEWS IN ONE IMAGE", scale 7), subtitle, double
  rule, black ticker bar, then a 2 x 3 grid of six news cards, then a
  footer rule with the sources line. Each card has a coloured kicker
  bar, a two-line headline (scale 3), up to four lines of body
  (scale 2, word-wrapped at 37 characters), an accent-coloured footer
  line and a geometric icon at bottom right.

## Facts (all verified 29 Nov 2026 — see VERIFICATION-20261129.md)

1. Spain votes in a snap general election; Sanchez called it after MPs
   rejected his housing laws; polls put his Socialists behind a
   right-wing bloc. **No result is shown** — polls close 20:00 CET.
2. Netanyahu and Eisenkot hold unity-government talks to break
   Israel's election deadlock.
3. Myanmar military strikes hit a wedding venue and a school.
   Casualties are **attributed** ("residents say ... Reuters could
   not verify the tolls"); no single death toll is stated as fact.
4. Pakistan sends troops to Saudi Arabia under the Mecca defence pact
   (Aug 2026), amid Houthi attacks.
5. KMT holds Taipei — Chiang Wan-an wins a second term with 53.7%;
   DPP takes 10 mayoral races to the KMT's 11. Beijing said Sunday
   reunification cannot be stopped.
6. Philippines challenges Chinese research ship Tan Suo Er Hao in its
   EEZ off Ilocos Norte, accusing China of an illegal survey.

## Determinism

No network, no random numbers, no timestamps, no environment input.
The PNG contains no metadata chunks. Running `python3 main.py` twice
produces byte-identical output (verified by sha256 — see README).

## Verification performed

- `python3 main.py` run twice; both runs wrote `output/entry.png`.
- sha256 of the two runs compared — identical.
- PNG header checked (signature, 1024 x 1024, 8-bit RGB) and file
  size confirmed under 1 MiB.
- Image viewed: all six headlines, bodies, kickers and footers fit
  inside their cards with no overflow or clipping.
- Import list checked in Python: only `math`, `os`, `struct`, `zlib`.

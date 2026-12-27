STX 1.0 OCR application profile • controlled fixtures only
See §16 of the specification. All tests are illustrative. No new archive fields.

Run python -B verify.py (Python 3.12, assertions enabled) and node reader.mjs
(Node 24). No added dependencies. Use only these small trusted files.
Expect 18 header diagnostics in Python and PASS from both readers.
Both readers verify all 3 valid files and 10 queries per file. The eight
ranges.json vectors test full-flow NFC and scalar offsets. Each row gives
two adjacent strings (no separator), a query and the first match as triples
[run, inclusive scalar start, exclusive scalar end]. The readers also check
malformed records. These examples do not implement a production editor,
a complete STX validator or a general search UI.

reading.stx contains a synthetic invoice, two columns, a sideways invoice
and a simulated OCR error with a decomposed accent, a hyphen and a line
override. Layout arrays encode the reviewed order; they are not OCR guesses.
Each .layout.json is a separate application record for one archive digest.
corrected.stx changes the first run on page 4 and its provenance.
recompressed.stx uses the same content at a different compression level.
reject-flags.stx is invalid on purpose. Never use it as writer output.
vectors.json: rounding rows [value,width,expected]; queries
[page,query,join_reviewed_hyphens,expected_run_indices]; rotated_boxes
are [x,y,width,height] in sideways pixels. Page numbers start at 1.
Run indices start at 0. Revision migration assumes a known edit lineage
and unchanged source tables. Do not infer identity between unrelated files.

Optional: in a disposable copy, run python -B ocr_inputs.py to print the
recognition results. python -B ocr_build.py regenerates the data in place.
Uses Pillow 13, DejaVuSans.ttf and Tesseract 5.5.0 with English data.
Font and engine changes can affect output. The negative ZIP relies on the
observed Python 3.12.16 zipfile behavior. stx_support.archive writes the
positive ordinary ZIP examples without private APIs. No ZIP64 or budgets.
python -B storage.py regenerates storage.json (Pillow 13, no OCR).
Compression sizes can vary. Storage probes exclude supplementary data.

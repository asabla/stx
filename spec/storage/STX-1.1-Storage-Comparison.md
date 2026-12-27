# STX 1.1 storage comparison

Measured 12 September 2026. Informative engineering exercise; not a format requirement.

**The additions scale linearly with the records and metadata bytes stored. They do not introduce exponential growth.** The required records have a small measured cost on dense pages. Image references remain small in absolute bytes, but their percentage cost is larger on sparse pages. Per-run overrides can have a material cost.

## What changed

STX 1.1 adds a required producer record and page processing status. Optional image-reference metadata identifies an external image and its coordinate frame. Granularity can be stated once per page and overridden per run. Existing text strings, geometry, stacking and run order are unchanged in every matched comparison.

Four variants were encoded:

- **Baseline:** STX 1.0 with the original spatial records.
- **Required records:** STX 1.1 with producer identity and page status; mapping and granularity absent.
- **With image references:** required records, one shared original-source artifact, one distinct reference-image artifact per page, a page mapping and page granularity. Each image record includes a 64-character digest and a retrieval URI.
- **With 25% run overrides:** the mapped variant, plus an explicit `unspecified` granularity override on every fourth run, starting at run zero. This is a stress case for repeated optional properties, not a recommended encoding for uniform pages.

## Dense-page result

All values below use 1,000 pages, 500 runs per page, and DEFLATE level 6. Sizes are complete STX archive bytes, including JSON, CBOR and ZIP records. Increases are relative to 1.0.

| Variant | Archive bytes | Added bytes | Increase |
| --- | --- | --- | --- |
| STX 1.0 | 3,631,112 | 0 | 0.00% |
| Required records | 3,639,866 | 8,754 | 0.24% |
| With image references | 3,710,691 | 79,579 | 2.19% |
| With 25% run overrides | 4,002,169 | 371,057 | 10.22% |

The image-reference variant adds about 80 bytes per page in this 1,000-page case. The required-only variant adds about 9 bytes per page. Shared manifest information contributes a fixed cost that is more visible in small documents.

## Page-count scaling

500 word runs per page, DEFLATE level 6. These values are added compressed archive bytes, not total archive size.

| Pages | Required records | Image references | 25% run overrides |
| --- | --- | --- | --- |
| 1 | 46 | 246 | 546 |
| 10 | 120 | 921 | 3,855 |
| 100 | 901 | 7,906 | 37,109 |
| 1000 | 8,754 | 79,579 | 371,057 |

![Storage growth with page count and run count](storage-growth.svg)

The left plot uses linear axes. Its near-straight curves show the measured page-count scaling. The right plot isolates uncompressed added data while increasing run count on a single page. Page metadata stays fixed; per-run overrides grow with the number of affected runs.

## Content density matters

1,000 pages at DEFLATE level 6. Each percentage compares the same text and geometry in 1.0 and 1.1.

| Synthetic input | Runs/page | Required increase | Mapped increase | Mapped added bytes/page |
| --- | --- | --- | --- | --- |
| word | 500 | 0.24% | 2.19% | 79.6 |
| line | 50 | 0.59% | 5.46% | 80.9 |
| sparse | 10 | 3.45% | 29.53% | 81.9 |
| empty | 0 | 7.00% | 62.96% | 81.5 |
| varied | 500 | 0.11% | 0.83% | 89.0 |

The empty-page case deliberately includes reference-image metadata. That information is optional. Its large percentage increase describes a small baseline file, not runaway growth. The varied-text case uses 24-character hexadecimal strings; it tests lower text repetition and is not representative prose.

## Compression-level sensitivity

100 pages with 500 word runs each. The format permits writer-selected DEFLATE levels. This table separates that choice from added fields.

| DEFLATE level | Baseline bytes | Required increase | Mapped increase | Override increase |
| --- | --- | --- | --- | --- |
| 1 | 424,756 | 0.25% | 1.99% | 12.86% |
| 6 | 363,498 | 0.25% | 2.17% | 10.21% |
| 9 | 363,286 | 0.25% | 2.18% | 10.18% |

## Why growth is linear

Let P be the number of pages, A the number of external artifact records, K the number of run overrides, and U the total bytes of variable metadata strings. The added uncompressed storage is O(1 + P + A + K + U).

The producer record is stored once. Processing status, reference dimensions and default granularity are stored per page. Artifact records are shared by ID. A run override contains one bounded literal and does not copy the page or source. IDs are bounded integers. No new structure recursively copies other records or creates all possible run-to-run relationships.

For bounded strings, one reference image per page and a fixed override fraction, storage grows in proportion to page and run count. If an application supplies increasingly long URIs or an independently increasing number of artifacts, its actual stored metadata controls the cost. The format does not promise constant overhead regardless of supplied content.

Compressed increments need not be perfectly linear or strictly positive in every individual case. DEFLATE sees changed byte sequences, and field insertion can change compression matches. The raw structure explains the growth class; the measurements quantify selected compressed cases.

For the required-only variant in this exercise, the raw addition is exactly 61 bytes for the chosen producer object plus 10 bytes per `complete` page, or 9 bytes per `no-text` page. A granularity-only properties map with `unspecified` adds 14 raw bytes per affected run in these fixtures. These constants depend on the selected fields and literals; they are not universal compressed-byte costs.

## What this exercise does not measure

- External source documents, retained reference PNG files, OCR alternatives, polygons, annotation history and other separately retained data are excluded. Their storage can exceed the STX metadata cost. Total workflow storage is STX bytes plus retained external bytes, with any external deduplication applied separately.
- No actual OCR engine, document converter, source corpus, recognition accuracy, image fidelity or end-to-end memory benchmark was run. Synthetic hashes simulate distinct image identities; the exercise does not generate those reference images or claim external verification. A separate mapped specification fixture includes a real PNG.
- Retention requirements may change total storage even when STX growth is small. There is no measured percentage for that wider workflow without representative source and image files.
- All ZIP examples here use ordinary ZIP, fixed timestamps, empty extras/comments and UTF-8 flags. ZIP64 remains a normative requirement for general readers and is outside this experiment.
- The checks cover these generated models and archives. They are not independent certification of every format rule or every producer.

## Reproduction and checks

The experiment encoded 104 archives across five synthetic text families, page counts 1, 10, 100 and 1,000, a separate run-count sweep, and DEFLATE levels 1, 6 and 9. Every comparison used identical spatial content. Baseline data was compared with decoded 1.1 data after removing only the added metadata. The fixture checker checked 1.1 structural and reference constraints, and Python's ZIP reader checked CRCs. Raw manifest bytes, raw page bytes, compressed member sizes and ZIP overhead are recorded separately in the results.

Runtime: Python 3.12.14; zlib 1.3.2. Random seed: 271828 + zero-based page index. JSON uses compact separators. CBOR uses shortest deterministic encodings. Each page has an independent DEFLATE stream.

The reproduction package contains `measure_storage.py`, `stx_support.py`, `build_examples_1_1.py`, exact CSV/JSON results, four one-page STX samples, and this report. Run `python measure_storage.py` with Python 3.12. The measurement scripts use only the standard library. Rebuilding the separate PNG fixture requires Pillow. Rebuilding the chart requires Matplotlib. Compressor/runtime differences can change byte counts; the recorded environment produced the listed results. The tool paths assume the supplied project layout when run in place; the reproduction README gives the standalone directory layout.

## Practical conclusion

Use page defaults where the runs share a granularity. Add run overrides only where the value differs. Share source artifact records and retain external images according to application needs. The required 1.1 records have a small measured effect for dense text. Image-reference metadata remains roughly tens of bytes per page after compression in this exercise. Frequent run properties are measurable. None of these additions requires exponential growth.

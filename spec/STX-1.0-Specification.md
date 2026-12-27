# STX 1.0 - File format specification

Final: 27 December 2026. Includes the OCR application profile.

<span id="overview"></span>

# STX file format

A paginated Unicode and exact raster document format.

STX 1.0 packages searchable spatial text and a complete pixel representation of each page. Shared visual resources can be reused across pages. Every member is independently compressed with DEFLATE.

STX 1.0 · Final specification

This specification fixes the package profile, data model, CDDL schemas, and conformance rules for version `1.0`. Normative sections and the manifest and page CDDL files jointly define the archive. A separate CDDL file defines Companion 1.0. The optional [STX OCR 1.0 profile](#ocr) defines search, copy and selection. Its layout record is a separate file. This edition replaces the text-only 1.0. See [version identification](#extensions).

[Release history](#release) · [Visual reconstruction](#visual) · [Illustrated walkthrough](#visual-examples) · [OCR application profile](#ocr)

<span id="charter"></span>

## Scope & principles

STX 1.0 stores a paginated Unicode layer and a required visual layer. The Unicode layer preserves supplied text and approximate spatial bounds. The visual layer reconstructs exact RGBA8 sample values at each page's declared pixel dimensions.

| Included                                                              | Outside this version                                                                  |
|-----------------------------------------------------------------------|---------------------------------------------------------------------------------------|
| Text runs, orientation, granularity and text-processing status        | OCR models, layout inference and producer algorithms                                  |
| Complete raster targets, shared resources and integer placements      | Editable vectors, fonts, source drawing operations and arbitrary-resolution exactness |
| JSON manifest, deterministic CBOR pages and independent ZIP DEFLATE   | Arbitrary archive assets or unknown extension types                                   |
| Optional evidence and source identity; external companion association | Automatic external retrieval, semantic table models or recognition alternatives       |

Visual reconstruction MUST require only the STX package. External PNGs are optional evidence, never reconstruction dependencies. Source fidelity, source-page selection and recognition accuracy remain producer assertions. A package cannot prove that the selected target includes every page or region of an original source.

![The Unicode and visual layers serve different operations on the same page.](illustrations/two-layers.png)

The Unicode and visual layers serve different operations on the same page. [Editable SVG](illustrations/two-layers.svg)

<span id="terminology"></span>

## Terminology

Document  
A manifest and an ordered sequence of pages.

Page  
An extent, ordered text runs and a complete visual target, with independent page-body access.

Extent  
Page width and height in canonical integer units.

TextRun  
A Unicode string on one physical line, with approximate page-space bounds and a stacking value.

Reader  
Returns logical STX data from a package.

Writer  
Accepts normalized data and writes a conforming package.

Validator  
Checks format requirements and reports failures.

Producer  
Obtains text and declares raster targets from source documents; its acquisition pipeline is outside this format.

### Requirement language

**MUST** and **MUST NOT** state mandatory requirements. **SHOULD** and **SHOULD NOT** state recommendations; a deviation needs a reason. **MAY** states an option. These terms follow BCP 14 when capitalized. See [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html).

<span id="data-model"></span>

## Core data model

**Document**manifest · ordered pages**Page**extent · ordered runs**TextRun**`x · y · width · height · z · text`

- A Document MUST contain exactly one manifest. Its page list MAY be empty. Page count is derived from list length; there is no separate page-count field.
- Page and run counts MUST each be in the range 0 through 2,147,483,647. A Page MAY contain no runs.
- Page order is the order of the manifest list. Record order MUST be preserved within a page. Neither defines semantic reading order within that page.
- Each Page MUST contain width, height, and a run array. A page body MUST be decodable without decoding another page body; the manifest source and artifact tables MAY be needed.
- Page ordinals start at 1. At zero-based list index i, the member name MUST be `pages/` followed by the decimal value of i + 1, padded to at least six digits, followed by `.cbor`. Extra leading zeros are forbidden.
- For example, ordinals 1, 999999, and 1000000 map to `pages/000001.cbor`, `pages/999999.cbor`, and `pages/1000000.cbor`. Names are unique and case-sensitive.
- Run position is its zero-based index in the page array. Page ordinal and run index identify a record within this package; they are not persistent identifiers across edits.

### Immutable references

An external reference to a stored run MUST identify the SHA-256 digest of the complete STX archive bytes, the one-based page ordinal, and the zero-based run index. The digest is 64 lowercase hexadecimal characters. These three values form the revision reference. They are external reference data, not additional archive members or manifest fields.

A consumer MUST verify the digest and index ranges before resolving the reference. Recompression, insertion, reordering, splitting or correction can change the package digest. A consumer MUST NOT transfer a reference to different archive bytes without an explicit migration. Version 1.0 defines no persistent entity identity or character-range migration.

### Page records in 1.0

Page keys 0, 1 and 2 remain normalized width, normalized height and ordered text runs. Key 3 is text-processing status. Optional key 4 identifies external static PNG evidence; optional key 5 is default granularity. Required key 6 defines the complete raster target and reconstruction. Optional key 7 identifies the original source independently of evidence. Resource IDs, source IDs and external artifact IDs occupy separate namespaces.

A text-only reader MAY expose the Unicode layer without reconstructing pixels, but MUST identify the visual result as unverified. A visual reader needs the manifest, selected page and resources referenced by that page; it does not need other page bodies. Resources MUST NOT refer to other resources.

### Verification reuse

Whole-archive reference verification requires reading all archive bytes unless a prior trusted verification for the same immutable bytes is available. That verified result MAY be reused while immutability is guaranteed. A filename, URL, timestamp or unverified server claim alone is not such a guarantee. Recompression changes byte identity even if decoded samples and text are unchanged. Ordinary page reading does not require whole-archive hashing. STX 1.0 adds no independently authenticated remote-page identity contract.

<span id="geometry"></span>

## Geometry

Coordinates are relative spatial units. They do not encode DPI, pixels, inches, or source-format units.

Origin  
Top-left

X direction  
Right

Y direction  
Down

Page width  
`1,000,000` units

Page height  
Scaled by aspect ratio

Relative coordinates · axis-aligned bounds

### Normalization

Every page MUST have width `1,000,000`. Given positive source width Ws and source height Hs, use the same scale on both axes:

INTEGER NORMALIZATION

    scale       = 1000000 / Ws
    page.width  = 1000000
    page.height = round(Hs × scale)

    x, y, width, height = round(source value × scale)

Round to the nearest integer; exact halves round away from zero. Apply scaling after expressing source bounds in top-left, right/down page axes. A writer MUST reject values that cannot be represented in the permitted range; it MUST NOT wrap, saturate, or independently rescale an axis.

| Page aspect ratio | Width     | Height    |
|-------------------|-----------|-----------|
| 16:9 landscape    | 1,000,000 | 562,500   |
| 210:297 portrait  | 1,000,000 | 1,414,286 |

- Coordinates and z MUST be signed 32-bit integers: −2,147,483,648 through 2,147,483,647. Page height MUST be at least 1. Run width and height MUST be nonnegative.
- Zero-sized run bounds and empty text are allowed. Neither causes the record to be discarded.
- Negative x/y and bounds outside the page are allowed. A reader MUST preserve them; a derived display MAY clip to the page.
- Bounds extend from (x, y) to (x + width, y + height). Edge calculations MUST use at least signed 64-bit arithmetic. Calculated edges need not fit signed 32-bit range.
- The stored rectangle is axis-aligned in page coordinates, including for rotated text. Optional orientation describes the text; it MUST NOT be applied a second time to the rectangle.

### Stacking

Lower z values paint first. For equal z, earlier records paint first. z MUST NOT represent importance, heading level, or reading order. This defines stacking without specifying fonts, exact occlusion, or a complete renderer.

### Precision and representability

Each independently rounded scalar differs from its unrounded normalized value by at most 0.5 unit. An edge calculated by adding two rounded scalars can differ by up to 1 unit. Normalization does not preserve arbitrary source coordinates exactly. Very tall pages can exceed the signed 32-bit height limit. Very wide pages can round to height zero. Such inputs MUST be rejected rather than distorted.

![Text bounds use approximate normalized units; visual copies use integer pixels.](illustrations/coordinate-frames.png)

Text bounds use approximate normalized units; visual copies use integer pixels. [Editable SVG](illustrations/coordinate-frames.svg)

Visual dimensions determine the same page aspect ratio: normalized page height MUST equal round(pixel height × 1000000 / pixel width), using the existing rounding rule. If optional PNG evidence is supplied, its width and height MUST equal the visual dimensions. Visual placements MUST NOT pass through normalized text coordinates. At reference width 2,000,000 pixels, source X values 1 and 2 both normalize to 1; the visual pixel coordinates remain distinct.

<span id="text-runs"></span>

## Text runs

A TextRun states that a Unicode string occupies approximately one region of one page. A run may contain a glyph, word, or single-line span.

| Array position | Field      | Type                              |
|----------------|------------|-----------------------------------|
| 0              | x          | Signed 32-bit integer             |
| 1              | y          | Signed 32-bit integer             |
| 2              | width      | Nonnegative signed 32-bit integer |
| 3              | height     | Nonnegative signed 32-bit integer |
| 4              | z          | Signed 32-bit integer             |
| 5              | text       | CBOR UTF-8 text string            |
| 6, optional    | properties | Nonempty map of the keys below    |

- A run MUST have exactly six elements, or seven when properties are present. Missing core values, extra elements, and an empty properties map MUST be rejected.
- A run MUST remain on one physical text line and MUST NOT cross a change in writing orientation. Multiline text MUST be represented by separate runs with separate bounds.
- Text MUST contain valid Unicode scalar values in logical character order. Malformed UTF-8 and unpaired surrogates MUST be rejected.
- Text MUST NOT contain U+000A (LF), U+000B (VT), U+000C (FF), U+000D (CR), U+0085 (NEL), U+2028 (line separator), or U+2029 (paragraph separator). This is a semantic check in addition to the CDDL string type.
- Other valid scalar values, including tabs, combining marks, ligatures, directional controls, and zero-width characters, are permitted. Readers and writers MUST NOT silently normalize, trim, expand, or reorder the supplied text.
- Run strings MUST NOT be reversed to imitate bidirectional display order. Logical string order does not define reading order between runs. Character count does not specify glyph count or per-character positions.

### Typed properties

| Map key | Property       | Permitted value                                |
|---------|----------------|------------------------------------------------|
| 0       | orientation    | Integer −180000…179999, clockwise millidegrees |
| 1       | writing mode   | `horizontal-tb`, `vertical-rl`, `vertical-lr`  |
| 2       | base direction | `ltr` or `rtl`                                 |
| 3       | source ID      | Integer 0…2147483647                           |
| 4       | confidence     | Integer 0…10000                                |
| 5       | granularity    | glyph, word, line, span, unspecified           |

Orientation is the clockwise angle from page +X to the local text +X axis. Writing mode applies in this local frame: horizontal lines use its X axis; vertical lines use its Y axis. The rl/lr suffix identifies the side toward which successive vertical lines progress in the source layout. It does not impose ordering on STX runs.

Base direction supplies left-to-right or right-to-left bidirectional context. Missing orientation, writing mode, or base direction means unspecified, not a default value. Text display can use the [Unicode Bidirectional Algorithm](https://www.unicode.org/reports/tr9/); a reader that only returns stored values need not render text.

Source IDs MUST resolve in the manifest source table. Confidence is a source-reported score, not necessarily a calibrated probability or comparable across sources. Absent confidence means unavailable. Native text does not require a synthetic score.

### Declared granularity and selection

Page key `5` defines a default for its runs. Run-property key `5`, when present, overrides that default, including with `unspecified`. If both are absent, granularity is unspecified. Mixed granularity is permitted through run overrides; there is no mixed literal.

| Literal     | Meaning                                                                                                                         |
|-------------|---------------------------------------------------------------------------------------------------------------------------------|
| glyph       | One producer-identified displayed glyph, which may represent multiple Unicode scalar values.                                    |
| word        | One word unit identified by the producer for its script and segmentation method. Whitespace is not a universal word definition. |
| line        | One complete physical text line identified by the producer.                                                                     |
| span        | A single-line text segment with no stronger unit assertion.                                                                     |
| unspecified | No known granularity assertion.                                                                                                 |

These declarations describe available runs. They do not supply nested character or word positions. Readers MUST NOT present inferred sub-run bounds as stored geometry. A search match within a line or span has only that run's stored rectangle. Granularity and physical-line fidelity are source-dependent assertions; syntax validation cannot establish their accuracy.

An application MAY define a stricter selection profile outside STX, but MUST check effective granularity for every relevant run and state its segmentation requirements. A page default alone does not establish that every run has that granularity. STX 1.0 defines no universal word-selection profile, text offsets, or exact glyph outlines.

<span id="visual"></span>

## Visual reconstruction

Every page MUST contain visual key 6. Its closed map defines the full raster result. Version 1.0 supports exactly one manifest `visual_profile`: `rgba8-srgb-copy`.

| Visual key | Value                               | Meaning                                             |
|------------|-------------------------------------|-----------------------------------------------------|
| 0          | Positive signed 32-bit integer      | Output width in pixels                              |
| 1          | Positive signed 32-bit integer      | Output height in pixels                             |
| 2          | Four integers 0..255                | Background R, G, B, A samples                       |
| 3          | Ordered array of placements         | Each placement is \[resource ID, pixel X, pixel Y\] |
| 4          | Exact literal sample-exact          | Declared reconstruction contract                    |
| 5          | 64 lowercase hexadecimal characters | Expected reconstructed sample digest                |

### Exactness boundary

The output is a row-major sequence of 8-bit red, green, blue and alpha samples, in that order. RGB uses the sRGB encoding; alpha is linear, unassociated coverage, with 0 transparent and 255 opaque. All four bytes are significant, including RGB beneath zero alpha. No implicit color conversion, alpha premultiplication, palette expansion or resampling is performed by reconstruction.

Two conforming reconstructors given the same valid page MUST return the same dimensions and the same four bytes at every pixel. This is equality of decoded samples before display color management or scaling. It does not require identical screenshots on different devices, exact appearance at arbitrary zoom, or preservation of source fonts and drawing operations.

A producer MUST establish the declared RGBA8 target before encoding. Reducing a higher sample precision, converting a color space, selecting a resolution or flattening source content can lose source information. Such changes MUST be reported under the conversion rules. Sample-exact reconstruction applies to the declared target, not automatically to its source document. A writer MUST NOT label an approximation to that target as sample-exact.

### Resources and byte layout

The manifest MUST contain a `resources` array, which MAY be empty. Each resource record has `id`, `path`, `width` and `height`. IDs are unique integers from 0 through 2,147,483,647; dimensions are positive signed 32-bit integers. The path MUST be `resources/` followed by the decimal ID padded to at least six digits and `.rgba`, with no extra leading zeros. ID 0 uses `resources/000000.rgba`.

Each decompressed resource member MUST contain exactly 4 × width × height raw bytes. There is no header, CBOR wrapper, palette, PNG stream, row padding or additional compression wrapper. Samples are interleaved RGBA, left to right, top to bottom. Each resource member uses ZIP DEFLATE independently. The number of resources and the number of placements per page MUST each be at most 2,147,483,647.

All resource references MUST resolve. Every listed resource MUST be used by at least one page. Resource IDs need not be contiguous; resource table order has no rendering meaning. A resource can be copied many times on one page or shared by multiple pages. Matching pixel bytes can be deduplicated, but deduplication is a writer choice and is not a conformance requirement. A full-page resource is always a permitted fallback.

![A shared resource is stored once and copied through small placement records.](illustrations/resource-reuse.png)

A shared resource is stored once and copied through small placement records. [Editable SVG](illustrations/resource-reuse.svg)

### Deterministic copy operation

1.  Allocate or stream an output grid with the declared dimensions, initialized to the background RGBA value.
2.  Process placements in array order. Each contains exactly three nonnegative signed 32-bit integers: resource ID, pixel X and pixel Y.
3.  Copy the complete resource rectangle without scaling, rotation, interpolation, clipping or blending. Every destination RGBA byte is replaced by its corresponding resource byte. Later placements replace earlier pixels, including when the later alpha is zero.
4.  Require X + resource width ≤ page pixel width and Y + resource height ≤ page pixel height. Reject any out-of-bounds placement. No negative pixel placements are permitted.
5.  Compute the final sample digest and compare it with key 5. A mismatch MUST return an integrity error; the raster MUST NOT be returned as verified.

An empty placement list defines a uniform background page. Unicode runs and their stacking values MUST NOT be painted on top of this raster during reconstruction. The raster already includes the chosen text appearance. Search overlays are a separate display operation. Text `z` keeps its existing meaning for derived text views; visual ordering is the placement array order.

![Reconstruction fills the background, copies resources in order, and verifies the final samples.](illustrations/reconstruction.png)

Reconstruction fills the background, copies resources in order, and verifies the final samples. [Editable SVG](illustrations/reconstruction.svg)

### Sample digest

SHA-256 input is the following exact concatenation: the nine ASCII bytes `STX-RGBA8`, one zero byte, width as an unsigned 32-bit big-endian integer, height in the same representation, then all final row-major RGBA bytes. Key 5 is the lowercase hexadecimal digest. Including dimensions distinguishes grids with the same sample-byte sequence but different shapes.

This digest checks internal reconstruction consistency. It does not authenticate the producer or prove agreement with an external original. It differs from an artifact or revision digest, which covers complete file bytes. A digest supplied in an untrusted page does not independently bind that page to an expected document.

### Coverage and completeness

The visual result always covers the entire declared pixel grid, including its background. A graph-only page may have text status `no-text` and a fully verified visual result. Text status MUST NOT be interpreted as visual completeness. A successful reconstruction means that all pixels match the declared target digest; source selection and external fidelity remain separate claims. If a writer cannot encode the full declared target within implementation limits, it MUST reject it. It MUST NOT silently omit visible regions or emit a partial visual target under this profile.

### Resource budgets

Implementations MUST check dimensions, products, sums and byte ranges before allocation or copying. Use checked unsigned 64-bit arithmetic or a wider type for 4 × width × height and output byte offsets. Enforce finite configurable limits for total decoded resources, output pixel bytes, placement count, total copied sample bytes and reconstruction work. Many repeated or overlapping placements can require substantial work even when the stored file is small. Resource-limit errors are distinct from invalid-format and integrity errors.

<span id="container"></span>

## Container & CDDL

An `.stx` file MUST be a single ZIP archive. It MUST contain exactly `manifest.json`, the listed page members and the listed raster resource members. A zero-page document contains only the manifest. Directory entries, arbitrary assets, semantic layers, a `mimetype` member, and unlisted members MUST be rejected.

### ZIP profile

Use the record definitions in [PKWARE APPNOTE 6.3.10](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT), subject to these STX restrictions:

- Every member MUST use DEFLATE, method 8. Members MUST be compressed independently. Compression level is a writer setting and does not change conformance.
- Names MUST be the exact ASCII names specified above, encoded as UTF-8. The UTF-8 flag (bit 11) MUST be set. Maximum member-name length is 25 bytes. Names MUST NOT contain alternate separators, traversal components, or URI escapes.
- Only regular-file members are permitted. Reject symbolic links, encrypted or split archives, and self-extracting prefixes. Member order in the ZIP MAY differ from manifest order.
- Only general-purpose bits 1 and 2 (DEFLATE options), 3 (data descriptor), and 11 (UTF-8) are permitted. All other bits MUST be zero. Only the ZIP64 extended-information extra field, ID 0x0001, is permitted; duplicate extra-field IDs are forbidden.
- Readers MUST support ordinary ZIP and ZIP64. Writers MUST use ZIP64 when a size, count, or offset cannot be represented in ordinary ZIP, and MAY use it for smaller values. ZIP64 version 2 features are excluded.
- The central directory MUST be complete and identify each local member exactly once. Names, compression methods, and flags MUST match between local and central headers. Sizes, offsets, and CRC values MUST agree wherever specified, including ZIP64 replacements.
- Streaming writers MAY use bit 3. Such members MUST have a ZIP data descriptor with signature 0x08074b50. Local CRC/size placeholders MUST follow APPNOTE; descriptor values MUST agree with the central directory. The archive is valid only after its index and end records are complete.
- Archive and member comments MUST be empty. Byte ranges MUST be in bounds and non-overlapping. Permit only local records, their compressed data and optional descriptors, the central directory, optional ZIP64 end records, and the ordinary end record. Reject leading/trailing data, unindexed local records, and gaps outside these records.
- On reading a member, verify decompressed length and CRC-32 against the index. The DEFLATE stream MUST end within its declared compressed byte range; unused trailing bytes in that range are forbidden. CRC failure is an integrity error, not an empty page.

ZIP timestamps and platform attributes do not define document semantics. A writer SHOULD use fixed timestamps and stable member order for reproducibility. Identical compressed archive bytes across compression libraries are not required. STX adds no mandatory whole-archive checksum member or signature. Each page requires the sample digest in §7. Transport may use `application/octet-stream`; this specification does not claim a registered STX media type.

### JSON manifest

The manifest MUST be UTF-8 JSON without a BOM. Reject duplicate keys before constructing the object. Integer fields MUST use integer lexical form without fractions or exponents. Reject invalid strings, unknown fields, and values that do not match the manifest CDDL. Object key order and insignificant JSON whitespace are not significant.

### CBOR page encoding

Each decompressed page member MUST contain exactly one CBOR item, with no trailing bytes. Apply [RFC 8949 core deterministic encoding](https://www.rfc-editor.org/rfc/rfc8949.html#section-4.2.1): shortest integer and length encodings, definite lengths, and map keys ordered by their encoded bytes. The CDDL permits only integers, text strings, arrays, and maps. Reject other types, tags, duplicate keys, unknown keys, and unlisted literal values.

### Normative CDDL

Use [CDDL, RFC 8610](https://www.rfc-editor.org/rfc/rfc8610.html), for both schemas. CDDL defines structural acceptance. ZIP rules, line separators, reference resolution, count limits, and nonempty properties maps are additional normative checks. A file MUST satisfy all layers.

[Download manifest CDDL](stx-manifest-1.0.cddl) · [Download page CDDL](stx-page-1.0.cddl)

### Manifest CDDL

    ; STX 1.0 - normative JSON manifest schema. Root: stx-manifest.
    ; UTF-8, no BOM, duplicate keys or unpaired surrogates.
    ; Integer fields use integer lexical form, without fractions/exponents.
    stx-manifest = {
      format: "STX",
      version: "1.0",
      coordinate_base: 1000000,
      pages: [* page-path],
      producer: producer-record,
      visual_profile: "rgba8-srgb-copy",
      resources: [* raster-resource],
      ? artifacts: [* artifact],
      ? metadata: document-metadata,
      ? sources: [* text-source],
      ? extensions: []
    }
    page-path = tstr .regexp "pages/[0-9]{6,10}[.]cbor"
    id = 0..2147483647
    nonempty-text = tstr .size (1..2147483647)
    sha256 = tstr .regexp "[0-9a-f]{64}"
    producer-record = {
      name: nonempty-text,
      version: nonempty-text
    }
    artifact = {
      id: id,
      sha256: sha256,
      media_type: nonempty-text,
      ? uri: nonempty-text
    }
    document-metadata = {
      ? title: tstr,
      ? author: tstr
    }
    text-source = {
      id: id,
      type: "native" / "recognition" / "manual",
      ? name: tstr
    }
    ; All maps are closed. Unknown fields/literals are rejected.
    ; Page count: 0..2147483647. Paths follow manifest order, starting at 1,
    ; padded to at least 6 digits with no extra leading zeros.
    ; IDs are unique within each table; all page/run references resolve.
    ; Artifact IDs and text-source IDs are separate namespaces.
    ; Digests identify exact complete external file bytes, not decoded pixels.
    ; media_type is lowercase type/subtype with no parameters or whitespace;
    ; both tokens use RFC 6838 restricted-name syntax, max 127 bytes each.
    ; uri is an absolute URI per RFC 3986, no fragment or data scheme.
    ; Do not fetch automatically. External bytes are not archive members.
    ; Only manifest.json, listed pages and listed raster resources are members.
    ; Every member uses independent ZIP DEFLATE, method 8.
    ; Extensions are absent or empty. All normative package rules apply.

    ; A resource body is raw RGBA8 bytes, not CBOR or PNG.
    ; Its exact length is 4 * width * height. No row padding or headers.
    ; Resource IDs are unique; every resource is used by at least one page.
    ; Path: resources/ + decimal ID padded to at least 6 digits + .rgba.
    ; Extra leading zeros are forbidden. All references resolve.
    raster-resource = {
      id: id,
      path: tstr .regexp "resources/[0-9]{6,10}[.]rgba",
      width: 1..2147483647,
      height: 1..2147483647
    }

### Page CDDL

    ; STX 1.0 - normative CBOR page schema. Root: stx-page.
    ; Exactly one CBOR item, no trailing bytes. RFC 8949 section 4.2.1.
    ; Definite lengths, shortest encodings, bytewise sorted map keys.
    ; Reject duplicate keys, floats, tags, unknown keys and literals.
    stx-page = {
      0: 1000000,        ; page width
      1: positive-int32, ; page height
      2: [* text-run],   ; ordered runs
      3: processing-status,
      ? 4: page-reference,
      ? 5: granularity,  ; page default; absent means unspecified
      6: visual-page,
      ? 7: source-origin
    }
    int32 = -2147483648..2147483647
    nonnegative-int32 = 0..2147483647
    positive-int32 = 1..2147483647
    processing-status = "complete" / "no-text" / "partial" /
                        "failed" / "not-processed" / "unknown"
    granularity = "glyph" / "word" / "line" / "span" / "unspecified"
    page-reference = {
      0: nonnegative-int32, ; optional external static PNG evidence
      1: positive-int32,    ; width in pixels
      2: positive-int32     ; height in pixels
    }
    source-origin = {
      0: nonnegative-int32, ; original artifact ID
      ? 1: positive-int32   ; original page ordinal, when meaningful
    }
    visual-page = {
      0: positive-int32, ; output pixel width
      1: positive-int32, ; output pixel height
      2: [uint8, uint8, uint8, uint8], ; background R,G,B,A
      3: [* placement],
      4: "sample-exact",
      5: tstr .regexp "[0-9a-f]{64}" ; reconstructed sample digest
    }
    uint8 = 0..255
    placement = [
      resource: nonnegative-int32,
      pixel-x: nonnegative-int32,
      pixel-y: nonnegative-int32
    ]
    text-run = [
      x: int32,
      y: int32,
      width: nonnegative-int32,
      height: nonnegative-int32,
      z: int32,
      text: tstr,
      ? properties: run-properties
    ]
    run-properties = {
      ? 0: -180000..179999, ; clockwise millidegrees
      ? 1: "horizontal-tb" / "vertical-rl" / "vertical-lr",
      ? 2: "ltr" / "rtl",
      ? 3: nonnegative-int32, ; text-source ID
      ? 4: 0..10000,         ; source-reported confidence
      ? 5: granularity       ; overrides the page default
    }
    ; Empty run-properties maps are forbidden; omit element 7 instead.
    ; Run count: 0..2147483647. complete requires at least one run.
    ; no-text, failed and not-processed require zero runs.
    ; partial and unknown permit any run count, including zero.
    ; Visual dimensions determine the page aspect ratio by normal rounding.
    ; Placements copy full resources at integer pixels in array order.
    ; No blend, scale, rotation, interpolation, clipping or implicit text paint.
    ; Copy all four sample bytes, including RGB when alpha is zero.
    ; Resource rectangles must fit entirely inside the output pixel grid.
    ; Empty placements define a uniform background page.
    ; Digest: SHA-256("STX-RGBA8" + 0x00 + width_u32be + height_u32be
    ;                 + final row-major interleaved RGBA bytes).
    ; Ref key 0 resolves to image/png. Match visual width and height.
    ; Static PNG Third Edition only: forbid acTL, fcTL and fdAT chunks.
    ; Origin key 0 resolves to an external artifact. Omit origin key 1 for
    ; an unpaginated source; do not invent a page number.
    ; Run key 5 overrides page key 5; absent at both means unspecified.
    ; Text uses valid Unicode scalar values in logical order on one line.
    ; Forbid U+000A, U+000B, U+000C, U+000D, U+0085, U+2028, U+2029.
    ; No silent normalization, trimming, expansion or character reordering.
    ; Preserve negative x/y, out-of-page bounds, zero bounds and empty text.
    ; Edge sums use at least signed 64-bit arithmetic.
    ; Bounds are page-aligned; orientation MUST NOT rotate them again.
    ; Lower z paints first; equal z uses run order. Neither is reading order.
    ; Missing orientation, writing mode and base direction are unspecified.
    ; Confidence is not necessarily a probability or comparable by source.
    ; All normative Unicode, reference, geometry and package rules apply.

### Companion CDDL

    ; STX Companion 1.0 - external UTF-8 JSON, not an STX archive member.
    ; Closed maps, reject duplicate keys, invalid Unicode and unknown literals.
    stx-companion = {
      profile: "STX-COMPANION",
      version: "1.0",
      output_sha256: digest,
      inputs: [* digest],
      evaluations: [* evaluation],
      attachments: [* attachment]
    }
    digest = tstr .regexp "[0-9a-f]{64}"
    evaluation = {
      feature: nonempty,
      outcome: "preserved-exactly" / "preserved-approximately" /
               "discarded" / "rejected" / "not-evaluated",
      reason: nonempty,
      ? output_page: 1..2147483647,
      ? output_run: 0..2147483647
    }
    attachment = {
      role: "source-transform" / "richer-geometry" / "processing-evidence",
      sha256: digest,
      media_type: nonempty,
      schema_uri: nonempty,
      ? uri: nonempty,
      ? output_page: 1..2147483647,
      ? output_run: 0..2147483647
    }
    nonempty = tstr .size (1..2147483647)
    ; A run scope requires page scope. Scopes resolve in the output package.
    ; Output and inputs identify complete immutable file bytes, not pixel hashes.
    ; Input digests must be unique. Unknown input identity is an empty list,
    ; not a fabricated digest. No input-selection completeness is implied.
    ; schema_uri is an absolute URI identifying the attachment's data schema.
    ; uri and media_type follow STX artifact rules. No automatic retrieval.
    ; Absence of an evaluation means unknown, not preserved.
    ; Digests bind bytes, not author identity. No self-hash of this companion.

<span id="metadata"></span>

## Metadata & provenance

The manifest permits only the fields in its CDDL. All maps are closed.

| Field           | Required | Rule                                                     |
|-----------------|----------|----------------------------------------------------------|
| format          | Yes      | Exact string STX                                         |
| version         | Yes      | Exact string 1.0                                         |
| coordinate_base | Yes      | Exact integer 1000000                                    |
| pages           | Yes      | Ordered page paths                                       |
| producer        | Yes      | Closed object with nonempty name and version strings     |
| artifacts       | No       | External artifact records defined below                  |
| metadata        | No       | Optional title and author strings                        |
| sources         | No       | Shared text-source records                               |
| extensions      | No       | Empty array only                                         |
| visual_profile  | Yes      | Exact literal rgba8-srgb-copy                            |
| resources       | Yes      | Closed resource records defined in Visual reconstruction |

### Producer identity

`producer.name` and `producer.version` identify the application that assembled this STX document, including a converter. Both MUST be nonempty UTF-8 strings with at most 2,147,483,647 encoded bytes. They are descriptive identity claims, not authenticated signatures. They do not establish OCR engine identity, processing history, source coverage or reproducibility. A converter MUST identify itself rather than invent the original producer.

### Text-source records

Each source has a unique integer `id` in 0 through 2,147,483,647, a `type` of `native`, `recognition`, or `manual`, and an optional descriptive `name`. Native means source text extraction; recognition means recovered text; manual means human-entered or human-corrected text. Run-property key 3 refers to this table. Missing or duplicate IDs are invalid references. Unused source records are allowed. Record order implies no priority. When an acquisition method does not fit a defined type, omit the reference rather than invent a literal.

### External artifacts

| Field      | Required | Rule                                                                                 |
|------------|----------|--------------------------------------------------------------------------------------|
| id         | Yes      | Unique integer 0 through 2147483647 in the artifact table                            |
| sha256     | Yes      | SHA-256 of complete external file bytes; exactly 64 lowercase hexadecimal characters |
| media_type | Yes      | Lowercase type/subtype; no parameters or whitespace                                  |
| uri        | No       | Absolute URI; a retrieval hint, not identity                                         |

Artifact IDs and text-source IDs use separate namespaces. Artifact `media_type` tokens MUST follow the restricted-name syntax in [RFC 6838 section 4.2](https://www.rfc-editor.org/rfc/rfc6838.html), each at most 127 ASCII bytes. Artifact `uri` MUST be an absolute URI under [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html), with no fragment. Implementations MUST NOT fetch it automatically. Missing URI means that the application resolves the digest through external storage. Empty artifact tables and unused records are permitted. Duplicate IDs MUST be rejected; duplicate digests are permitted.

An artifact reference stores identity and location metadata only. It MUST NOT embed bytes through a data URI or put additional members in the STX archive. Artifact bytes MUST remain external. The external-artifact table is distinct from the required internal visual-resource table. An STX reader needs no external image decoder or network access to reconstruct the visual result. An application that uses an external file MUST verify its digest first. An unavailable file means unresolved external content, not an invalid STX package. A digest mismatch is an integrity error for that external content.

### Exact visual reference

Page key `4`, when present, is the closed map below. When absent, the page has no external PNG evidence mapping: a reader MUST NOT infer an external mapping from source names or page order.

| Map key | Required | Meaning                                                          |
|---------|----------|------------------------------------------------------------------|
| 0       | Yes      | Artifact ID of the exact reference image                         |
| 1       | Yes      | Reference image width in pixels, positive signed 32-bit integer  |
| 2       | Yes      | Reference image height in pixels, positive signed 32-bit integer |

Reference key 0 MUST resolve to an artifact whose media type is `image/png`. The referenced file MUST be a static PNG conforming to the PNG Third Edition (24 June 2025) of the exact page view against which the geometry was measured. Width and height MUST match its decoded pixel array. Pixel coordinates use the top-left outer corner as origin, X right and Y down. Pixel (i,j) occupies \[i,i+1\] on X and \[j,j+1\] on Y. Image density and orientation metadata MUST NOT alter this coordinate frame.

Normalize from this pixel frame using the geometry rules in section 5. Page height MUST equal round(reference height × 1000000 / reference width), with exact halves away from zero. An STX point maps back to reference pixels by multiplying both coordinates by reference width / 1000000. This mapping retains the rounding error described in section 5. Validators MUST check the aspect-ratio relationship using overflow-safe integer arithmetic.

Optional PNG evidence must describe the same full pixel frame as the visual target. Any crop, rotation or nonlinear correction must already be reflected in that frame. Inverse mapping to an unprocessed original remains outside the core format.

### Page processing status

Page key `3` MUST be one of these literals. It records the producer's result for the declared page view, not the confidence or correctness of its text.

| Status        | Meaning                                                                                    | Allowed run count |
|---------------|--------------------------------------------------------------------------------------------|-------------------|
| complete      | The intended text acquisition for this page finished and returned runs.                    | At least one      |
| no-text       | Acquisition finished and returned no runs. This does not prove the image is blank.         | Zero              |
| partial       | Acquisition is incomplete; stored runs are the available result.                           | Any               |
| failed        | Acquisition failed and no usable result is supplied.                                       | Zero              |
| not-processed | No text acquisition was performed.                                                         | Zero              |
| unknown       | Processing evidence is unavailable, including unsupported evidence in a legacy conversion. | Any               |

A writer MUST reject a status/run-count contradiction. Failed acquisition with retained usable runs MUST use `partial`. Status describes the selected view only; it does not establish that all pages or regions of an original source were selected. A zero-page document states no source coverage. Readers and bindings MUST expose status and mapping availability separately from run count and parse success.

Title and author are descriptive claims. Empty metadata objects are allowed. Metadata strings allow line breaks; the single-line restriction applies to run text only. Recognition alternatives, language metadata, pipeline histories, correction history and arbitrary embedded assets are outside 1.0. Retain them externally when required.

### Static PNG evidence profile

PNG evidence MUST reject any `acTL`, `fcTL` or `fdAT` chunk, including a one-frame animation with a distinct default image. The reference image is the static image described by IHDR and IDAT under [PNG Third Edition](https://www.w3.org/TR/2025/REC-png-3-20250624/). Reject malformed PNG structure and invalid CRCs when verifying external evidence. Matching its file digest alone does not verify the PNG profile. Core package validation does not fetch external evidence.

The evidence supplies a coordinate frame and optional source comparison. It does not define a color-conversion pipeline or override the internal visual samples. Pixel comparison with evidence requires an explicitly selected conversion into the RGBA8 target profile. External evidence remains optional, even for visual reconstruction.

### Original-source association

Optional page key 7 is a closed map: key 0 is the original external artifact ID; optional key 1 is its one-based page ordinal. Key 0 MUST resolve in the artifact table. Use ordinal 1 for an intrinsically single-page source. Omit key 1 for a source without intrinsic pagination. Do not invent page numbers. This association is permitted without external PNG evidence. It identifies origin, not a geometric inverse transform or complete source coverage. The earlier PNG-reference keys 3 and 4 are not accepted in 1.0; converters move them to this source-origin map.

<span id="extensions"></span>

## Extensions & versioning

STX 1.0 uses closed schemas. The reserved extensions field is absent or empty. Unknown fields, literals and members MUST be rejected. Readers MUST select explicitly supported format versions; they MUST NOT infer compatibility from version numbers.

New fields or accepted values require a new format version. Changed meanings of existing core fields require a new major version. Future semantic layers MUST NOT redefine spatial text or visual sample semantics. The 27 December 2026 release resets the version sequence. To identify this edition, check format STX, version 1.0, visual_profile rgba8-srgb-copy and the required resources array, even for an empty document. A reader MUST reject an earlier text-only 1.0 manifest under this specification. Never fall back to another schema after a validation failure.

### Conversion requirements

For historical 2.0, validate the original first. Preserve page data, resource bytes and source associations. Set the current version and converter identity, then validate the output. Regenerate revision references, layout records and companions only after verifying the mappings. A renumbered file has a new byte identity.

A converter MUST select its target version explicitly and identify itself as producer. Conversion from a historical text-only edition requires a complete RGBA8 target for every page. If no adequate source or reference pixels are available, the converter MUST reject the visual upgrade. Text rectangles alone cannot reconstruct original glyphs or graphics. A synthetic rendering from text MAY be a new target only when the conversion report identifies the changed fidelity; it MUST NOT be represented as exact recovery of the original appearance.

Move historical 1.1 PNG-reference source keys 3 and 4 to 1.0 page key 7. Preserve known text status; use unknown where evidence is unavailable. Copy other supported text and metadata fields without inventing missing values. Upgrading an external PNG requires static-profile verification; reject animation or report an explicit static-frame conversion as a new artifact with a new digest.

Conversion to a historical text-only format removes the visual layer and resource table. The converter MUST report the lost reconstruction capability and any other discarded or approximated information. It MUST NOT merely change the version string. Retaining external raster files can preserve a visual capability for a wider system, but does not make the resulting text archive self-contained.

Use the external STX Companion 1.0 profile below for exchanged conversion reports. Evaluate source features as preserved-exactly, preserved-approximately, discarded, rejected or not-evaluated. Missing evaluations MUST NOT be interpreted as preserved. Unsupported input features and malformed target files are distinct results.

<span id="conformance"></span>

## Conformance & safety

| Role      | Required behavior                                                                                                                                                               |
|-----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Reader    | Validate the package index and manifest at open; validate each requested page before returning a completed successful result. Preserve fields, strings, and record order.       |
| Writer    | Validate the normalized model, encode deterministic CBOR pages, write the manifest and DEFLATE members, and complete the ZIP index. Invalid data must not be silently repaired. |
| Validator | Check every member and all format rules. Report an affected member, field, or byte location when available.                                                                     |
| Producer  | No producer pipeline or accuracy conformance is defined by this file-format specification.                                                                                      |

### Validation boundaries

Opening a document does not assert that every page has been validated. A reader MAY validate page bodies lazily. A full-file conformance claim requires all pages to pass. Streaming APIs MUST label emitted data unverified until that member’s syntax, semantics, length, and CRC checks finish. A damaged page MUST NOT be silently returned as empty.

### Error categories

| Category              | Examples                                                                                                         |
|-----------------------|------------------------------------------------------------------------------------------------------------------|
| invalid-format        | Malformed ZIP/JSON/CBOR, wrong types, unknown fields or enum values, invalid geometry, forbidden line separators |
| invalid-reference     | Missing page member, incorrect ordinal path, duplicate source ID, missing source reference                       |
| integrity-error       | CRC mismatch or decompressed-size mismatch                                                                       |
| unsupported-version   | Version other than an explicitly supported version                                                               |
| unsupported-extension | Nonempty extension list                                                                                          |
| resource-limit        | Configured processing budget exceeded                                                                            |
| io-error              | Input cannot be read or a seek fails                                                                             |

When several failures are present, an implementation MAY report the first detected failure. Diagnostic wording and API error numbers are not part of the file format.

### Resource and safety rules

- Readers MUST document and enforce finite configurable limits for member count, index and manifest size, per-member and total decompressed bytes, string bytes, nesting depth, and run count. These are implementation budgets, not additional file-validity limits.
- Check declared lengths before allocation and enforce byte limits during decompression. A resource-limit result MUST NOT be described as a malformed file. Do not allocate solely on an untrusted declared length.
- Decoders MUST use overflow-safe arithmetic. Check offsets and lengths against the available archive before reading.
- Readers MUST NOT extract paths outside the package, execute content, or fetch external resources automatically. Render strings as text rather than executable markup.
- Unknown member names, symbolic links, traversal paths, and unsupported archive features MUST be rejected. A reader need not extract members to a filesystem.

Performance measurements, fuzzing, and independent-reader comparisons assess implementations. They do not leave the format’s acceptance rules open or require another specification approval.

### Evidence and external validation

Structural validation checks types, reference IDs, status/run-count consistency and normalized reference dimensions without external files. It cannot prove correct recognition, complete source coverage, physical-line fidelity, granularity accuracy, correct external dimensions or source-page selection. A consumer MUST NOT describe package validity as proof of these properties. External verification, when requested, is a separate result. Unverified external assertions MUST remain identified as unverified.

Page-level random access requires decompression of the selected page member. Version 1.0 defines no index for direct access to a run inside that stream. Implementations must size their per-page budgets accordingly.

### Visual validation

Open-time checks MUST validate manifest resource IDs, names, dimensions and complete member indexing. Page checks MUST validate its visual map, reference existence, dimensions, placements, declared byte lengths and aspect ratio. A text-only or lazy result MUST identify any unread resources and unchecked sample digest as unverified.

A full-file conformance claim requires all resources and pages to pass, all resources to be used, and all reconstructed sample digests to match. A visual reader MUST verify the selected page and all resources it uses before returning a verified raster. External PNG profile checks, source comparison, producer accuracy and color conversion remain separate from internal package conformance.

<span id="companion"></span>

## External companion profile

STX Companion 1.0 is a separate UTF-8 JSON document. It is never an STX archive member and is not needed for page reconstruction. Its closed CDDL schema defines output identity, input identities, scoped conversion evaluations and typed attachments.

`output_sha256` identifies the complete output STX archive bytes. Inputs are unique SHA-256 digests of complete input file bytes. Use an empty input list when identities are unknown; this does not assert complete input coverage. Verify the output digest before resolving page/run scopes. Every output_run requires output_page; indices must resolve in that exact output revision.

Evaluations carry a nonempty feature identifier, outcome and explanation. Attachments carry a role of source-transform, richer-geometry or processing-evidence, a complete-file digest, media type and absolute schema URI. The schema URI identifies the external payload contract; it does not authorize retrieval or execution. Attachment data formats are not silently inferred from their role. Optional retrieval URIs follow the artifact rules. Unknown fields and role literals are rejected.

A companion is associated through its output digest, regardless of filename. The output STX need not refer back to the companion, which avoids a self-hash cycle. Digests do not authenticate authors. A delivery claiming to include conversion evidence MUST include the companion and any attachments needed for that claim, or report missing dependencies explicitly. The STX archive alone remains sufficient for reconstruction.

[Download companion CDDL](stx-companion-1.0.cddl)

<span id="examples"></span>

## Examples & test vectors

[Two-page visual STX](examples/1.0/visual.stx) · [Graph-only STX](examples/1.0/graph-only.stx) · [Reference samples as PNG](examples/1.0/reference.png) · [Validation cases](examples/1.0/checks.json)

The visual example contains a thin border, graph strokes, text appearance and three copies of one checkbox tile per page. It uses two identical pages to demonstrate cross-page resource sharing. The graph-only file has no text runs, text status no-text, and a complete visual result.

These are bounded specification fixtures, not a producer or complete reference library. The source and byte-copy reconstruction were compared for identical RGBA samples. The package contains all resources required for reconstruction.

<span id="visual-examples"></span>

## Reconstruction walkthrough

Move through the actual placements from the downloadable example. Each step copies one complete resource. The final image includes the text appearance, so the Unicode layer is not painted again.

![Final reconstructed example: border, text, graph and three checkbox marks](examples/1.0/reconstructed.png)

Final reconstructed page. The byte-copy decoder matches all reference RGBA samples.

<span id="release"></span>

## Release record

**STX 1.0 is finalized, 27 December 2026.** This baseline retains the visual and text layers and adds the optional OCR profile. Historical editions: [2.0](https://stx-format-specification.emilsoderling.chatgpt.site/versions/2.0/index.html), [1.1](https://stx-format-specification.emilsoderling.chatgpt.site/versions/1.1/index.html) and [text-only 1.0](https://stx-format-specification.emilsoderling.chatgpt.site/versions/1.0/index.html).

| Review finding            | Resolution                                                                                                                                                |
|---------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------|
| F1: Visual content        | Required raw RGBA resources and ordered copy placements preserve all selected target pixels.                                                              |
| F2: Exactness             | Byte-identical RGBA8 sRGB samples at a declared size; display and source-operation equality are outside scope.                                            |
| F3: External storage      | All reconstruction dependencies are inside STX. External originals and evidence are optional and counted separately when retained.                        |
| F4: Size optimization     | Shared resources, background defaults and a full-page fallback; actual size trade-offs are measured below. No universal compression advantage is claimed. |
| F5: Identity access cost  | Cold whole-archive hashing and safe reuse of trusted immutable verification are explicit.                                                                 |
| F6: PNG selection         | Static PNG Third Edition evidence; animation chunks explicitly rejected.                                                                                  |
| F7: Coordinate precision  | Visual placement uses integer pixels, independently of approximate normalized text bounds.                                                                |
| F8: Completeness          | Text-processing status is unchanged; visual sample verification is separate.                                                                              |
| F9: External associations | Typed companion profile and independent source origin, including unpaginated inputs.                                                                      |

Vector paths, reusable vector shapes, glyph masks and alternative visual codecs are not defined by 1.0. Raw sample tiles provide one complete, closed reconstruction method. Their efficiency depends on content and resource selection. The format does not prescribe producer segmentation or repetition detection. Future optimizations require equal-fidelity measurements and explicit versioned schemas.

### Storage with the same reconstructed samples

These synthetic 480 × 320 RGBA8 targets compare total required visual storage, counting identical external PNGs once. No original-source retention or external reports are required for these fixtures. The historical 1.1 comparison includes a text archive and externally resolved PNG bytes; it assumes the test harness already supplies the association. STX 1.0 includes all reconstruction resources in its archive.

| Repeated illustrated page count | 1.0 shared tiles | 1.0 separate full-page resources | 1.1 text + one shared PNG |
|---------------------------------|------------------|----------------------------------|---------------------------|
| 1                               | 4,897 bytes      | 6,807 bytes                      | 6,985 bytes               |
| 10                              | 7,833 bytes      | 65,437 bytes                     | 8,669 bytes               |
| 100                             | 37,110 bytes     | 651,680 bytes                    | 25,424 bytes              |

Shared tiles reduce duplication relative to storing a full raster resource for every page. They do not guarantee a smaller total than another representation with equivalent sharing. At 100 identical illustrated pages, the shared PNG plus text archive is smaller than the 1.0 tiled archive. For ten independently generated noise pages, the 1.0 archive is 6,149,836 bytes; the PNG files alone total 6,155,829 bytes before adding any text archive or association metadata. This near equality is not a general advantage claim.

Storage grows with distinct sample bytes, placements, pages and metadata. Sharing removes repeated sample storage without exponential growth. Inputs with little repetition remain expensive; no codec guarantees compact lossless encoding of every input.

Each fixture page has 614,400 output sample bytes. A straightforward decoder holds that output plus required decoded resources; a streaming implementation may use less. The largest individual resource in the full-page/noise cases has 614,400 decoded bytes. The decoder can cache shared resources between pages. Cold retrieval requires the manifest, selected page and its referenced resources; cached retrieval can reuse resources. No timing, peak-process-memory or network benchmark is claimed.

[Download exact storage results](examples/1.0/storage-results.json) · [Download reconstruction and measurement scripts](examples/1.0/reproduction.zip) · [Historical text-only 1.0/1.1 metadata exercise](storage.html)

<span id="ocr"></span>

## OCR application profile

**STX OCR 1.0** is optional. It defines a separate layout record for search, copy and selection. The archive alone does not specify reading order. An application can reconstruct a page without the record.

For profile conformance, a writer MUST supply a valid layout record. A reader MUST validate it before use and follow the copy, search, selection and fallback rules below. The profile does not change archive or Companion validity. Examples, review guidance, editor guidance and benchmarks are informative.

[OCR layout CDDL](stx-ocr-1.0.cddl) · [Download the OCR test kit](examples/1.0/ocr-tests.zip) · [Four-page sample](examples/1.0/ocr/reading.stx) · [Matching layout record](examples/1.0/ocr/reading.layout.json)

### Reading order and copy

Keep the original OCR blocks and lines for review. Preview the intended sequence beside the image. Assign each independent reading sequence to a **flow**. Use separate flows for independent columns. A table may need one flow per row. Do not infer this decision from a fixed column split, stacking order or the size of a gap.

| Page 2   | Left flow       | Right flow     |
|----------|-----------------|----------------|
| Heading  | Project Alpha   | Project Beta   |
| Team     | New York team   | London team    |
| Schedule | Ships in May    | Ships in June  |
| Decision | Budget approved | Review pending |

Read down each column. A search for “New York team Ships in May” finds six runs. “team London” would cross the gutter and returns no match. Copy keeps the line break after “team”.

Use the closed `stx-ocr` schema. The separate UTF-8 JSON object has four fields: `profile` (“STX-OCR”), `version` (“1.0”), `output_sha256` (the complete STX file digest from §4) and `pages` (one array per page in manifest order). Each page lists its flows in copy order. Each flow is a nonempty array of `[run_index, join_before]` pairs. For example, the first two words on page 2 are `[[0,"none"],[1,"space"]]`. Supply the record with the archive. A file name alone does not establish a match. If multiple records match, require explicit selection or use fallback.

Apply the JSON syntax rules in §8, including integer syntax. Check the digest, page count, pair types and join names. Each page uses every zero-based run index exactly once, in range. A page without runs uses an empty array. Start every flow with `none`. Reject duplicate keys, unknown fields and invalid joins. If the record is missing, invalid, ambiguous or stale, ignore it in full. Label the order **inferred**. Treat each run as a separate flow in stored order. Preview multi-run copy before confirmation. A matching digest binds the record to a revision; it does not prove that the layout is correct.

### Search and selection

| Join before run | Copy inserts  | Search inserts                                                                              |
|-----------------|---------------|---------------------------------------------------------------------------------------------|
| `none`          | Nothing       | Nothing. Use for adjacent punctuation or text without spaces.                               |
| `space`         | One space     | One space (U+0020).                                                                         |
| `line`          | One line feed | One space.                                                                                  |
| `hyphen`        | One line feed | One space. In optional joined search, remove the preceding final U+002D and insert nothing. |

Use `hyphen` only after a run ending in U+002D identified as a line-break hyphen. The default retains it. Joined search finds “international” across “inter-” and “national”. Copy preserves the hyphen and line break. Separate copied flows with two line feeds. Never search across flows or pages.

Apply joins first. Normalize the entire derived flow and the query to Unicode NFC. Compare scalar values exactly, including case. An empty query or a match with only inserted separators returns no hit. Preserve other whitespace. Map each match back to its original runs and half-open Unicode scalar ranges. Offsets start at zero in each stored run. Include the start and exclude the end. Track all contributing scalars when normalization combines or reorders them. Return ranges in flow order, then by offset. For example, “e” and a combining acute accent in adjacent runs both contribute to a match for “é”. Inserted separators have no stored bounds. Keep the original strings in logical order for copy. Do not write normalized text back to STX.

Select the stored rectangle of every contributing run. Prefer word runs when segmentation supports them. Store the transcript once. Resolve run property 5 before page key 5, even for an explicit `unspecified`. On page 1, “125.00” selects a word. On page 4 the same query selects the entire line “Total due 125.00 USD”. Label the latter **line only**. Mark any estimated character bounds as inferred.

### Orientation and review

The following implementation guidance and test results are informative.

Show text acquisition status, recognition review and pixel verification separately. For example: **complete · needs review · pixels verified**. Show the transcript beside the image. Check unexpected empty results, suspected rotation and low scores in context. A score has no universal pass threshold.

Page 3 keeps the original sideways pixels. Rotate a working copy clockwise by 90 degrees for recognition. To map an upright rectangle (x, y, w, h) back to this counterclockwise source, use (y, W − x − w, h, w), where W is the upright width. Normalize against the sideways width. Store orientation −90000 millidegrees. Display the mapped box once. Other transforms need their own inverse.

### Save, migrate and redact

1.  Keep the original bytes on a no-op save. When bytes change, verify the old reference against its original document. Treat even a recompressed file as a new revision.
2.  In a known edit history, compare the page, its source context, text, bounds and verified pixels. The example transfers an index only for a unique, unchanged page with the same run list. A page 4 correction then preserves the page 1 bookmark. Review split runs, ambiguous repeats, missing pages and other uncertain matches. Never reuse an index solely because it is in range.
3.  Record each confirmed old and new reference. Report unresolved annotations. Rebuild affected layout records and companions against the new digest. Deliver them with the new file. A manual correction can change the text source and remove an obsolete OCR score while the scan still shows the original image.

**Text correction is not redaction.** Remove sensitive content from text, visible pixels and underlying resources, including tiles hidden by later copies. Review retained revisions, external records, previews and indexes. Use only a vetted blank template for shared backgrounds.

### Writer checks and diagnostics

Inspect the finished file. Check bit 11 (mask `0x0800`) in both ZIP headers for every member, including ASCII names. Compare all flags as required by §8. The kit contains a writer with explicit headers and a [deliberately invalid archive](examples/1.0/ocr/reject-flags.stx). A successful ZIP read alone does not establish STX validity.

For an integer coordinate v and positive source width W, divide \|v\| × 1000000 by W using wide integers. Add one to the quotient if twice the remainder is at least W. Restore the sign, then check the allowed range. At width 128, +1 becomes +7813 and −1 becomes −7813. Rounding ties to even gives the wrong result here.

Offer a diagnostic report with the operation, application and writer versions, OCR mode, page, run count, effective granularity, status, verification stage and association result. For example: `invalid-format: manifest.json, local, expected bit 11 set, flags 0x0000`. Distinguish invalid format, integrity failure and resource limits. Report the affected budget. Omit text, images, local paths and full document identifiers by default.

### What the fixtures verify

On synthetic pages, Tesseract 5.5.0 English modes 3 and 6 both read across the gutter and misread the sideways invoice. The upright working copy recovered all 14 invoice words. Python 3.12.16 cleared bit 11 on all nine members when writing the negative example with `zipfile`. Both original STX visual examples already set the flag correctly.

Separate Python and Node readers checked three valid archives, their reconstructed pixels, all 14 sideways boxes, ten queries per archive, copy behavior and the unchanged bookmark target. The Python tests also cover uncertain migrations. Both readers also checked eight scalar-range cases and rejected malformed layout records. These bounded tests do not certify general readers, ZIP64 support or OCR accuracy.

### Storage at equal pixel fidelity

Each synthetic page is 512 × 256 pixels. Values are bytes. Each STX includes a manifest, an unprocessed text layer and one full-page resource. The PNG columns contain images only. All three representations decode to the same RGBA values. No external records are required for these targets.

| Input      | Native PNG | RGBA PNG | STX     |
|------------|------------|----------|---------|
| Two colors | 229        | 1,383    | 1,652   |
| Grayscale  | 825        | 2,077    | 3,776   |
| Noisy gray | 86,906     | 137,923  | 128,602 |

Ten identical forms used 3,825 bytes. Changing one pixel per form required 14,029 bytes with separate images or 4,028 with a shared clean form and a reusable pixel. The latter two files reproduce identical targets. Real scans can differ at many more positions. Count any required application records separately. [Storage data](examples/1.0/ocr/storage.json)

---
name: extend-stx
description: Use when adding or changing STX producer, Rust core, archive encoding, or exported C ABI behavior in this repository.
---

Read AGENTS.md. Identify the affected contract and cite its section in the working notes. Compare the 27 December release prose and CDDL before changing stored bytes.

1. Choose the narrowest boundary. Put rendering and OCR in adapters. Put reusable checked logic in stx-core. Keep the C wrapper limited to marshaling, lifetimes and error translation.
2. Start with a synthetic input whose expected samples or source coordinates can be checked independently. Include a failure near the relevant bound. For compression work compare decoded samples, not archive hashes.
3. For an export, update the header and ABI reference together. Keep widths, symbol names, ownership rules and calling convention compatible. Check nulls, sizes, alias requirements and error outputs. Never expose Rust layouts through C.
4. Run the Rust gates in AGENTS.md. Link the C consumer to the actual release library. Use tests/check_archive.py to verify emitted bytes. Extend the independent checks for new operations. Do not claim support on targets that did not run.
5. For a new adapter, document input assumptions and the mapping back to the original page. Never synthesize empty text to conceal recognition failure.

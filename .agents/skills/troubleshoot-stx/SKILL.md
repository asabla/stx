---
name: troubleshoot-stx
description: Use to reproduce an STX build, native linker, ABI, archive, rendering, OCR layout or Pages fault and isolate its first failing stage.
---

Read AGENTS.md. Collect the target triple, SDK and ABI versions, operation, status, expected result and a minimal synthetic input. Keep diagnostic content out of commit messages and PR bodies.

1. Reproduce in a clean build using the lockfile. Compare the C tutorial with the affected caller. For load failures, check architecture, library search path, import library and stx_abi_version before investigating page logic.
2. For archive faults, inspect both ZIP headers and the member list. Check bit 11, method 8, lengths and CRC. Then check the manifest, deterministic CBOR, reference ranges and final sample digest. Separate format failures, budget limits and integrity errors.
3. For mismatched pixels, compare row order, straight alpha, hidden RGB and placement order. For search faults, verify the external layout digest and join boundaries. Never reuse an annotation by index alone after an edit.
4. For site failures, run python tools/pages.py, inspect the first failing path or digest, then check the Pages source, main branch and deployment job. Do not change the checksum to suppress a failure.
5. Add a minimal regression case at the failing boundary. Run the relevant gate from AGENTS.md. State the observed cause and any remaining uncertainty.

---
name: document-stx
description: Use when authoring STX tutorials, procedures, contract reference, design explanations, release documentation or GitHub Pages navigation.
---

Read AGENTS.md and docs/publishing.md. Distinguish the file contract from currently shipped SDK operations.

1. Identify the reader and task. Use [Diátaxis](https://diataxis.fr/): a tutorial ends with an observable result; a how-to solves a real task; reference lists precise inputs and outputs; explanation states reasons and tradeoffs.
2. Keep the [README](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) short. Include purpose, value, first use, support and maintainers. Prefer relative repository links.
3. Write direct instructions in Simplified Technical English. Check examples against the public header and the 27 December 2026 release. Label optional profiles and implementation limits explicitly.
4. Update docs sources and navigation together. Use project-relative site URLs. Do not hand-edit _site or change normative wording in a guide. For a release, verify the approved ZIP and SHA-256 together.
5. Build with python tools/pages.py. Run changed tutorial commands. Check keyboard navigation, headings, tables, narrow screens and the relevant downloads. Keep source and deployment checks separate.

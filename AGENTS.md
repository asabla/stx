# Working on STX

Use the repository skills in `.agents/skills` for their named tasks: `extend-stx`, `troubleshoot-stx`, and `document-stx`. Read the relevant skill before editing.

## Contracts

- The format baseline is the 27 December 2026 STX 1.0 release in `spec/`. Run `python tools/pages.py` and consult `_site/spec/STX-1.0-Specification.md` and the matching CDDL. Never treat the historical text-only 1.0 as this edition.
- Keep file format, SDK, ABI and optional profiles independently versioned. Do not silently extend closed maps or enums. Do not edit the released package to match implementation changes.
- Keep source adapters, rendering and recognition outside the core and its C interface. Report only capabilities that callers can use. The initial operation encodes one RGBA page.
- Keep unsafe code in the ABI crate. State safety requirements, lifetimes, ownership, size limits and errors. Keep existing consumers working within ABI 1. No panic may unwind into C.
- Preserve exact RGBA including transparent RGB. Do not equate complete OCR, correct text and verified pixels. Do not upload private fixtures or credentials.

## Source and review

Apply [Code with intent](https://code-intent-evidence.emilsoderling.chatgpt.site/) R-01 through R-06 to all handwritten code. Keep checks beside the operations they check. Use one blank line between different operations. Use one responsibility per function and meaningful names. Use multiline control flow, narrow scopes and named intermediate values. Comments explain constraints. Do not extract helpers to satisfy metrics alone.

Review the purpose of each group manually. Review the diff for behavior changes, error paths, access controls and accessible navigation. The C review thresholds (40 statements, nesting 3) flag code for review. Explain exceptions. The distributed release snapshot and generated outputs are not handwritten repository code.

## Checks

Use rustup and Python 3.12. Install `tools/requirements.txt` in a virtual environment. Run the relevant checks from the repository root:

```sh
cargo fmt --all --check
cargo clippy --locked --workspace --all-targets -- -D warnings
cargo test --locked --workspace
cargo build --locked --release -p stx-abi
clang-format --dry-run --Werror include/stx.h tests/consumer.c
clang-tidy tests/consumer.c -- -Iinclude -std=c11
ruff format --check tests tools
ruff check tests tools
python tools/pages.py
```

For ABI work, run the external C program and independent archive check in [the tutorial](docs/tutorial.md). Consult the full [platform matrix](.github/workflows/abi.yml). Record verification in the task response, not in commit messages or PR descriptions.

## Commits and pull requests

Follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). Use `type(scope): reason or change` with an optional scope. If needed, add a short explanation of why. Keep the text readable in a terminal. No section headings, file lists, validation results or summaries. Use the breaking-change marker for incompatible changes.

Check recent pull requests for naming and structure. Match established practice. Otherwise use a Conventional Commit title and plain paragraphs explaining why the change is necessary. No headers, file lists, validation reports or summaries in the body. Prefer a conventional squash title or rebase that preserves conventional messages.

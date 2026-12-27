# STX

STX stores a document as searchable Unicode text and an exact image of each page at a declared resolution. A reader can retrieve one page without running the original application, loading its fonts or repeating OCR.

[File format specification](https://asabla.github.io/stx/spec/) · [STX 1.0 release package](spec/STX-1.0-Specification-Package.zip) · [C interface](include/stx.h)

This repository contains the 27 December 2026 specification, a Rust core and a C ABI. The first SDK build writes one RGBA page, normalizes coordinates and calculates the page digest. It does not yet read arbitrary STX files, extract text, render PDFs or run OCR.

## Get started

Install Rust through rustup. The repository selects its toolchain. Build the shared and static libraries from the repository root:

```sh
cargo build --locked --release -p stx-abi
```

Use [the C tutorial](docs/tutorial.md) to create a two-pixel document. For prebuilt libraries, open a successful [ABI workflow run](https://github.com/asabla/stx/actions/workflows/abi.yml) and download the artifact for your target.

## Documentation

- [Build, link and troubleshoot](docs/how-to.md)
- [ABI contract and limits](docs/reference.md)
- [Why rendering and recognition are separate](docs/explanation.md)
- [Publish the documentation](docs/publishing.md)

## Help and contributions

[asabla](https://github.com/asabla) maintains STX with [contributors](https://github.com/asabla/stx/graphs/contributors). Use [GitHub Issues](https://github.com/asabla/stx/issues) for questions or reproducible faults. Include the platform, SDK version, operation, status and a minimal synthetic example. Omit private document content.

Read the [contributor instructions](AGENTS.md) before changing the format or ABI.

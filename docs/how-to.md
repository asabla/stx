# Link the SDK and diagnose errors

## Choose a library

Open [Build C ABI](https://github.com/asabla/stx/actions/workflows/abi.yml), select a successful run and download its artifact. Match the CPU, operating system and runtime of your caller. Unpack it and add the included header directory to your compiler search path.

| Target | Shared | Static |
| --- | --- | --- |
| Linux x86-64, GNU | libstx.so | libstx.a |
| macOS ARM64 | libstx.dylib | libstx.a |
| Windows x86-64, MSVC | stx.dll with stx.dll.lib | stx.lib |

On Linux or macOS, supply `-Iinclude -Llib -lstx` with the library flags after the object files. Configure a runtime library path for your application. On Windows, link the import library and place the DLL beside the executable. Use the same distribution for the header and library. For static linking, run `cargo rustc --release -p stx-abi -- --print native-static-libs` on your target to identify system dependencies.

## Investigate a failed call

1. Compare the library's ABI version with the header. Check struct alignment, pointer width and calling convention before passing an image.
2. Check that the input is contiguous RGBA8 and the length is exactly four times the pixel count. Keep the allocation alive until the call returns.
3. For a range error, calculate the page height using the source width on both axes. Do not clamp an invalid height.
4. For a limit error, compare the input against the [SDK budget](reference.md). A budget failure does not establish that a document is invalid.
5. For a pixel mismatch, check channel order, alpha and the complete unmodified sample buffer. Use the [visual examples](spec/index.html#examples) for comparison.

## Report a reproducible fault

Use a synthetic image and include the platform, library version, operation, status, expected result and actual result. Remove private pixels, text, file paths and document identifiers. [Open an issue](https://github.com/asabla/stx/issues).

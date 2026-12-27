# C ABI 1

SDK 0.1.0 targets STX 1.0 (27 December 2026). [stx.h](https://github.com/asabla/stx/blob/main/include/stx.h) defines the C interface. Use the platform C calling convention and natural alignment. Do not pack the structures.

## Input and ownership

Pass `stx_raster_t` by value. Fields in order: `uint32_t width`, `uint32_t height`, `const uint8_t *data`, `size_t length`. Dimensions are pixels in 1 through 2,147,483,647. Length is bytes. Supply exactly width × height × 4 bytes, up to 256 MiB. Use row-major sRGB RGBA8, straight alpha, no padding. Keep the bytes readable and immutable during each call.

Pass non-null, writable, naturally aligned output slots. Slots must not overlap input or each other. On failure, outputs retain their previous values. The caller must supply valid storage. The library cannot detect dangling pointers or undersized allocations.

## Functions

| Function | Contract |
| --- | --- |
| stx_abi_version | Returns 1. Compare with STX_ABI_VERSION before other calls. |
| stx_normalize | Scales an int32 value by 1,000,000 divided by a positive uint32 source width. Writes int32, with ties away from zero. |
| stx_sample_digest | Writes 32 raw digest bytes for the declared raster. The page stores their lowercase hexadecimal form. |
| stx_encode_rgba | Writes an owned opaque archive handle. One page, one resource, no runs, text status not-processed. Ordinary ZIP only. |
| stx_archive_view | Writes a borrowed constant byte pointer and size_t byte count. The view is valid until the archive is freed. |
| stx_archive_free | Frees an owned archive once. Accepts null. Do not use the platform allocator. |

Calls with separate handles can run concurrently. Multiple threads may read an immutable handle. Finish all reads before freeing it. The encoder retains no input pointer. The library does not fetch files, apply color transforms or perform OCR.

## Status values

| Value | Meaning |
| --- | --- |
| 0 STX_OK | Success |
| 1 STX_INVALID | Null required pointer, invalid dimensions, zero denominator or wrong input length |
| 2 STX_RANGE | Normalized value outside int32, or page height rounds to zero |
| 3 STX_LIMIT | Input exceeds the implementation budget |
| 4 STX_INTERNAL | Encoding failure or caught Rust panic |

These are SDK results, not STX validator categories. The SDK has no general reader or validator yet. Incompatible calling conventions, ownership changes or struct layouts require a new ABI major. Adding compatible symbols does not change the file format.

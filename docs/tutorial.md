# Write your first page from C

Use Linux with a C11 compiler, rustup and Python 3.12. Start in the repository root. This exercise runs the same C program as the ABI build.

## Build the library

```sh
cargo build --locked --release -p stx-abi
```

Look for `libstx.so` and `libstx.a` in `target/release`. The first is a shared library. The second can be linked into an executable.

## Create a page

Open [the C program](https://github.com/asabla/stx/blob/main/tests/consumer.c). Its eight input bytes represent two pixels. One is red. The other is transparent but still has RGB values. The encoder must retain those values.

```sh
cc -std=c11 -Iinclude tests/consumer.c -Ltarget/release -lstx -o target/consumer
LD_LIBRARY_PATH=target/release target/consumer
python -m zipfile -l target/example.stx
```

Expect three members: `manifest.json`, `pages/000001.cbor` and `resources/000000.rgba`. The program borrows the archive bytes, writes them to disk, then frees the handle.

## Inspect the result

In an active Python virtual environment, run:

```sh
python -m pip install cbor2==5.7.1
python tests/check_archive.py
```

A successful check exits without output. It verifies both ZIP headers, CBOR encoding, raster bytes and the digest. The page measures 1,000,000 by 500,000 normalized units. Its status is `not-processed`: no text extraction was attempted. Compare this with [a page that has text](spec/index.html#examples).

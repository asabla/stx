"""Check bytes from the external C consumer without using the Rust encoder."""

from hashlib import sha256
import json
from pathlib import Path
import struct
from zipfile import ZIP_DEFLATED, ZipFile

import cbor2


def check_headers(archive, raw):
    for entry in archive.infolist():
        local_flags = struct.unpack_from("<H", raw, entry.header_offset + 6)[0]
        assert local_flags == entry.flag_bits == 0x0800, entry.filename
        assert entry.compress_type == ZIP_DEFLATED, entry.filename


def check_page(encoded, pixels):
    page = cbor2.loads(encoded)
    assert cbor2.dumps(page, canonical=True) == encoded
    assert page[0] == 1_000_000 and page[1] == 500_000
    assert page[2] == [] and page[3] == "not-processed"

    samples = b"STX-RGBA8\0" + struct.pack(">II", 2, 1) + pixels
    assert page[6] == {
        0: 2,
        1: 1,
        2: [0, 0, 0, 0],
        3: [[0, 0, 0]],
        4: "sample-exact",
        5: sha256(samples).hexdigest(),
    }


def check_archive(path):
    with ZipFile(path) as archive:
        check_headers(archive, path.read_bytes())
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["format"] == "STX" and manifest["version"] == "1.0"
        assert manifest["visual_profile"] == "rgba8-srgb-copy"
        assert manifest["coordinate_base"] == 1_000_000
        assert manifest["pages"] == ["pages/000001.cbor"]

        resource = "resources/000000.rgba"
        assert manifest["resources"] == [
            {"id": 0, "path": resource, "width": 2, "height": 1}
        ]
        assert sorted(archive.namelist()) == [
            "manifest.json",
            *manifest["pages"],
            resource,
        ]
        pixels = archive.read(resource)
        assert pixels == bytes([255, 0, 0, 255, 1, 2, 3, 0])
        check_page(archive.read(manifest["pages"][0]), pixels)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization.")
    check_archive(Path("target/example.stx"))

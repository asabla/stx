//! Fixed, ordinary ZIP layout for three members under the image size limit.
use flate2::{Compression, write::DeflateEncoder};
use std::io::{self, Write};

// ASCII names still require bit 11 in both STX headers.
const FLAGS: u16 = 1 << 11;
const DEFLATE: u16 = 8;
const DOS_EPOCH: u16 = 33;

pub fn pack(manifest: &[u8], page: &[u8], pixels: &[u8]) -> io::Result<Vec<u8>> {
    let members = [
        ("manifest.json", manifest),
        ("pages/000001.cbor", page),
        ("resources/000000.rgba", pixels),
    ];

    let mut output = Vec::new();
    let mut directory = Vec::new();
    for (name, data) in members {
        append(&mut output, &mut directory, name, data)?;
    }

    let offset = output.len() as u32;
    output.extend_from_slice(&directory);
    output.extend_from_slice(b"PK\x05\x06");
    let count = members.len() as u16;
    words(&mut output, &[0, 0, count, count]);
    output.extend_from_slice(&(directory.len() as u32).to_le_bytes());
    output.extend_from_slice(&offset.to_le_bytes());
    words(&mut output, &[0]);
    Ok(output)
}

fn words(output: &mut Vec<u8>, values: &[u16]) {
    for value in values {
        output.extend_from_slice(&value.to_le_bytes());
    }
}

fn append(
    output: &mut Vec<u8>,
    directory: &mut Vec<u8>,
    name: &str,
    data: &[u8],
) -> io::Result<()> {
    let mut compressor = DeflateEncoder::new(Vec::new(), Compression::default());
    compressor.write_all(data)?;
    let compressed = compressor.finish()?;

    let mut header = Vec::new();
    words(&mut header, &[20, FLAGS, DEFLATE, 0, DOS_EPOCH]);
    header.extend_from_slice(&crc32fast::hash(data).to_le_bytes());
    header.extend_from_slice(&(compressed.len() as u32).to_le_bytes());
    header.extend_from_slice(&(data.len() as u32).to_le_bytes());
    words(&mut header, &[name.len() as u16, 0]);

    let offset = output.len() as u32;
    output.extend_from_slice(b"PK\x03\x04");
    output.extend_from_slice(&header);
    output.extend_from_slice(name.as_bytes());
    output.extend_from_slice(&compressed);

    directory.extend_from_slice(b"PK\x01\x02");
    words(directory, &[20]);
    directory.extend_from_slice(&header);
    words(directory, &[0; 5]);
    directory.extend_from_slice(&offset.to_le_bytes());
    directory.extend_from_slice(name.as_bytes());
    Ok(())
}

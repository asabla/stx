use super::{BASE, Image};
use minicbor::Encoder;
use std::convert::Infallible;
use std::fmt::Write;

pub fn manifest(image: &Image<'_>) -> String {
    // All interpolated fields are integers or the crate's SemVer string.
    format!(
        r#"{{
  "format":"STX","version":"1.0","coordinate_base":{BASE},
  "producer":{{"name":"stx-core","version":"{}"}},
  "pages":["pages/000001.cbor"],"visual_profile":"rgba8-srgb-copy",
  "resources":[{{"id":0,"path":"resources/000000.rgba","width":{},"height":{}}}]
}}"#,
        env!("CARGO_PKG_VERSION"),
        image.width,
        image.height
    )
}

type EncodeError = minicbor::encode::Error<Infallible>;

pub fn encode(image: &Image<'_>, height: i32) -> Result<Vec<u8>, EncodeError> {
    let mut page = Encoder::new(Vec::new());
    page.map(5)?;
    page.u8(0)?.i32(BASE)?;
    page.u8(1)?.i32(height)?;
    page.u8(2)?.array(0)?;
    page.u8(3)?.str("not-processed")?;

    page.u8(6)?;
    write_visual(&mut page, image)?;
    Ok(page.into_writer())
}

fn write_visual(out: &mut Encoder<Vec<u8>>, image: &Image<'_>) -> Result<(), EncodeError> {
    let mut digest = String::with_capacity(64);
    for byte in image.digest() {
        write!(digest, "{byte:02x}").expect("String writes are infallible");
    }

    out.map(6)?;
    out.u8(0)?.u32(image.width)?;
    out.u8(1)?.u32(image.height)?;
    out.u8(2)?.encode([0_u8; 4])?;
    out.u8(3)?.encode([[0_u8; 3]])?;
    out.u8(4)?.str("sample-exact")?;
    out.u8(5)?.str(&digest)?;
    Ok(())
}

//! Single-page STX 1.0 production from already rendered pixels.
#![forbid(unsafe_code)]

mod archive;
mod page;

use sha2::{Digest, Sha256};

pub const BASE: i32 = 1_000_000;
pub const MAX_BYTES: usize = 256 * 1024 * 1024;

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    Invalid,
    Range,
    Limit,
    Encoding,
}

pub fn normalize(value: i32, width: u32) -> Result<i32, Error> {
    if width == 0 {
        return Err(Error::Invalid);
    }

    // Round the magnitude first: signed division truncates towards zero.
    let numerator = i64::from(value).abs() * i64::from(BASE);
    let denominator = i64::from(width);
    let rounded = (numerator + denominator / 2) / denominator;

    i32::try_from(rounded * i64::from(value.signum())).map_err(|_| Error::Range)
}

pub struct Image<'a> {
    width: u32,
    height: u32,
    pixels: &'a [u8],
}

impl<'a> Image<'a> {
    pub fn new(width: u32, height: u32, pixels: &'a [u8]) -> Result<Self, Error> {
        let dimensions = 1..=i32::MAX as u32;
        if !dimensions.contains(&width) || !dimensions.contains(&height) {
            return Err(Error::Invalid);
        }

        let bytes = u64::from(width) * u64::from(height) * 4;
        if bytes > MAX_BYTES as u64 {
            return Err(Error::Limit);
        }
        if bytes != pixels.len() as u64 {
            return Err(Error::Invalid);
        }

        Ok(Self {
            width,
            height,
            pixels,
        })
    }

    pub fn digest(&self) -> [u8; 32] {
        Sha256::new()
            .chain_update(b"STX-RGBA8\0")
            .chain_update(self.width.to_be_bytes())
            .chain_update(self.height.to_be_bytes())
            .chain_update(self.pixels)
            .finalize()
            .into()
    }

    pub fn encode(&self) -> Result<Vec<u8>, Error> {
        let height = normalize(self.height as i32, self.width)?;
        if height == 0 {
            return Err(Error::Range);
        }

        let manifest = page::manifest(self);
        let page = page::encode(self, height).map_err(|_| Error::Encoding)?;
        archive::pack(manifest.as_bytes(), &page, self.pixels).map_err(|_| Error::Encoding)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn geometry_has_signed_ties_and_checked_limits() {
        assert_eq!(normalize(1, 128), Ok(7813));
        assert_eq!(normalize(-1, 128), Ok(-7813));
        assert_eq!(normalize(i32::MIN, 1_000_000), Ok(i32::MIN));
        assert_eq!(normalize(i32::MIN, 1), Err(Error::Range));
        assert_eq!(normalize(1, 0), Err(Error::Invalid));
    }

    #[test]
    fn a_valid_raster_can_have_an_unrepresentable_page_height() {
        let pixels = vec![0; 4 * 2148];
        let image = Image::new(1, 2148, &pixels).unwrap();

        assert_eq!(image.encode(), Err(Error::Range));
    }
}

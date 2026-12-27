//! C ABI 1. Input views are borrowed only during a call.
use std::panic::{UnwindSafe, catch_unwind};
use stx_core::{Error, Image, MAX_BYTES};

const OK: i32 = 0;
const INVALID: i32 = 1;
const RANGE: i32 = 2;
const LIMIT: i32 = 3;
const INTERNAL: i32 = 4;

fn boundary(operation: impl FnOnce() -> Result<(), Error> + UnwindSafe) -> i32 {
    match catch_unwind(operation) {
        Ok(Ok(())) => OK,
        Ok(Err(Error::Invalid)) => INVALID,
        Ok(Err(Error::Range)) => RANGE,
        Ok(Err(Error::Limit)) => LIMIT,
        Ok(Err(Error::Encoding)) | Err(_) => INTERNAL,
    }
}

#[unsafe(no_mangle)]
pub extern "C" fn stx_abi_version() -> u32 {
    1
}

/// # Safety
/// A non-null output must be writable and aligned for one i32.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn stx_normalize(value: i32, width: u32, output: *mut i32) -> i32 {
    boundary(|| {
        if output.is_null() {
            return Err(Error::Invalid);
        }

        let result = stx_core::normalize(value, width)?;
        // SAFETY: The caller guarantees aligned storage for the result.
        unsafe { output.write(result) };
        Ok(())
    })
}

#[repr(C)]
#[derive(Clone, Copy)]
pub struct Raster {
    width: u32,
    height: u32,
    data: *const u8,
    length: usize,
}

impl Raster {
    unsafe fn borrow(&self) -> Result<Image<'_>, Error> {
        if self.data.is_null() {
            return Err(Error::Invalid);
        }
        if self.length > MAX_BYTES {
            return Err(Error::Limit);
        }

        // SAFETY: The caller owns an immutable region valid for the duration of this call.
        let bytes = unsafe { std::slice::from_raw_parts(self.data, self.length) };
        Image::new(self.width, self.height, bytes)
    }
}

/// # Safety
/// Input must cover length readable bytes. Output needs 32 non-overlapping writable bytes.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn stx_sample_digest(raster: Raster, output: *mut u8) -> i32 {
    boundary(|| {
        if output.is_null() {
            return Err(Error::Invalid);
        }

        // SAFETY: The input and destination follow the caller's span contract.
        let image = unsafe { raster.borrow()? };
        let digest = image.digest();
        // SAFETY: The destination has 32 bytes and cannot overlap the local digest.
        unsafe { output.copy_from_nonoverlapping(digest.as_ptr(), digest.len()) };
        Ok(())
    })
}

pub struct Archive(Vec<u8>);

/// # Safety
/// Input must cover length readable bytes. Output must be a separate writable pointer slot.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn stx_encode_rgba(raster: Raster, output: *mut *mut Archive) -> i32 {
    boundary(|| {
        if output.is_null() {
            return Err(Error::Invalid);
        }

        // SAFETY: The input is borrowed only while producing the owned archive.
        let bytes = unsafe { raster.borrow()? }.encode()?;
        let handle = Box::into_raw(Box::new(Archive(bytes)));
        // SAFETY: The caller supplied a separate slot and takes ownership on success.
        unsafe { output.write(handle) };
        Ok(())
    })
}

/// # Safety
/// Use a live archive and two distinct, writable, aligned output slots.
/// The borrowed data expires when the handle is freed.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn stx_archive_view(
    handle: *const Archive,
    data: *mut *const u8,
    size: *mut usize,
) -> i32 {
    if handle.is_null() || data.is_null() || size.is_null() {
        return INVALID;
    }

    // SAFETY: No slot aliases the live archive or another destination.
    unsafe {
        let bytes = &(*handle).0;
        data.write(bytes.as_ptr());
        size.write(bytes.len());
    }
    OK
}

/// # Safety
/// Pass null or one live handle exactly once, after all borrows end.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn stx_archive_free(handle: *mut Archive) {
    if !handle.is_null() {
        // SAFETY: Only stx_encode_rgba creates handles and the caller relinquishes it here.
        drop(unsafe { Box::from_raw(handle) });
    }
}

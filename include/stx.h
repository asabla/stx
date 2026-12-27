#ifndef STX_H
#define STX_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define STX_ABI_VERSION 1u
typedef int32_t stx_status_t;
enum { STX_OK = 0, STX_INVALID = 1, STX_RANGE = 2, STX_LIMIT = 3, STX_INTERNAL = 4 };

typedef struct stx_archive stx_archive_t;

/* Borrowed row-major sRGB RGBA8, straight alpha. No stride or row padding. */
typedef struct {
    uint32_t width;
    uint32_t height;
    const uint8_t *data;
    size_t length;
} stx_raster_t;

/* Outputs require distinct aligned slots and change only on success. */
uint32_t stx_abi_version(void);
stx_status_t stx_normalize(int32_t value, uint32_t width, int32_t *output);
stx_status_t stx_sample_digest(stx_raster_t raster, uint8_t output[32]);

/* The caller owns the archive. A view expires when its archive is freed. */
stx_status_t stx_encode_rgba(stx_raster_t raster, stx_archive_t **output);
stx_status_t stx_archive_view(const stx_archive_t *handle, const uint8_t **data,
                              size_t *size);
void stx_archive_free(stx_archive_t *handle);

#ifdef __cplusplus
}
#endif
#endif

#include "stx.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static void check_geometry(void) {
    int32_t result = 0;
    assert(stx_normalize(-1, 128, &result) == STX_OK);
    assert(result == -7813);

    assert(stx_normalize(1, 0, &result) == STX_INVALID);
    assert(stx_normalize(INT32_MAX, 1, &result) == STX_RANGE);
    assert(result == -7813);
    assert(stx_normalize(1, 1, NULL) == STX_INVALID);
}

static void check_digest(stx_raster_t image) {
    const uint8_t expected[] = {0x8c, 0x92, 0x06, 0x89, 0x3a, 0x31, 0xe5, 0x7c,
                                0xba, 0x24, 0x5f, 0x2e, 0xd4, 0x6e, 0x09, 0x86,
                                0xfc, 0xfa, 0x1a, 0x8c, 0x15, 0xee, 0x7c, 0xd2,
                                0x8c, 0x27, 0x7d, 0x59, 0x14, 0x7d, 0x89, 0xb9};
    uint8_t digest[32];
    assert(stx_sample_digest(image, digest) == STX_OK);
    assert(memcmp(expected, digest, sizeof digest) == 0);
}

static void write_archive(stx_archive_t *archive) {
    const uint8_t *bytes = NULL;
    size_t size = 0;
    assert(stx_archive_view(archive, &bytes, &size) == STX_OK);

    FILE *file = fopen("target/example.stx", "wb");
    assert(file != NULL);
    assert(fwrite(bytes, 1, size, file) == size);
    assert(fclose(file) == 0);
}

int main(void) {
    assert(stx_abi_version() == STX_ABI_VERSION);
    check_geometry();

    const uint8_t rgba[] = {255, 0, 0, 255, 1, 2, 3, 0};
    stx_raster_t image = {2, 1, rgba, sizeof rgba};
    check_digest(image);

    stx_archive_t *archive = NULL;
    assert(stx_encode_rgba(image, &archive) == STX_OK);
    write_archive(archive);
    stx_archive_free(archive);

    archive = NULL;
    image.length--;
    assert(stx_encode_rgba(image, &archive) == STX_INVALID);
    assert(archive == NULL);
    stx_archive_free(archive);
    return 0;
}

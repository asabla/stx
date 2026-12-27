# STX documentation

STX combines text that applications can search with pixels they can reproduce exactly. The reference SDK can create a single-page archive from raw RGBA samples. A file can contain text even though this first encoder does not extract it.

## Start with the file format

Read the [27 December 2026 specification](spec/index.html), step through [page reconstruction](spec/index.html#visual-examples), or download the [complete release](../spec/STX-1.0-Specification-Package.zip).

## Work with the SDK

- **Tutorial:** [Write a page with C](tutorial.md). Start with two pixels and inspect the resulting file.
- **How-to:** [Link the SDK and diagnose errors](how-to.md). Choose the right binary for your application.
- **Reference:** [ABI 1 functions and data types](reference.md). Check memory ownership, sizes and return values.
- **Explanation:** [How the producer fits together](explanation.md). Learn why page appearance, text and reading order are separate.
- **Maintainers:** [Build and publish the site](publishing.md).

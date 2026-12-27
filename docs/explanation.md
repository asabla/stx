# Why rendering and recognition are separate

A page image answers “what did the page look like?” Text runs answer “what text did the source or recognizer supply, and where?” A verified image digest cannot tell whether a recognizer read a zero as the letter O.

The first producer operation starts with a rendered page. It copies one full resource to pixel position (0, 0). That gives later storage optimizations an exact baseline. If a tiled representation changes even one hidden RGB byte under a transparent pixel, it has changed the target.

A PDF adapter can extract reliable native text without recognizing it again. A scanned page can require OCR. A mixed page can require both. These adapters belong outside the shared ABI so that an application can create archives without installing document renderers or language models.

## Reading order

Spatial order cannot resolve every two-column page or table. The optional [OCR layout record](spec/index.html#ocr) specifies which runs belong together. It binds to the final archive bytes. Recompression can invalidate that binding even when the pixels stay identical.

## Three version numbers

The format controls stored bytes. The SDK version identifies a software release. The ABI version describes how native callers exchange values. The historical text-only 1.0 and the current 1.0 share a version string. A reader must also check the visual profile and resource table. See [version identification](spec/index.html#extensions).

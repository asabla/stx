# Build and publish the documentation

Use Python 3.12 from the repository root in an active virtual environment.

```sh
python -m pip install Markdown==3.8.2
python tools/pages.py
python -m http.server 8000 --directory _site
```

Open [the local site](http://localhost:8000/). Check the specification, the reconstruction slider and the PDF download. Stop the server with Ctrl+C.

## Configure GitHub Pages

In [Settings → Pages](https://github.com/asabla/stx/settings/pages), select **GitHub Actions** as the source. Run [Publish STX documentation](https://github.com/asabla/stx/actions/workflows/pages.yml) on main. A push to main rebuilds and publishes the site. Pull requests build the same artifact without deployment rights.

## Update the specification

Use an approved STX release. Update the package and its matching checksum together. Keep the release ZIP intact. The build verifies its SHA-256 and the checksums inside it before staging the offline edition, figures, schemas and examples. The delivered snapshot is immutable; its archive links and PDF references preserve their historical destinations.

When changing editions, update the package name in the builder and links in the README and guides. Check that the generated site uses relative paths. Do not edit generated files under `_site`.

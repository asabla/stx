# Build and publish the documentation

Use Python 3.12 from the repository root in an active virtual environment.

```sh
python -m pip install Markdown==3.8.2
python tools/pages.py
python -m http.server 8000 --directory _site
```

Open [the local site](http://localhost:8000/). Check the specification, the reconstruction slider and the PDF download. Stop the server with Ctrl+C.

## Publish an approved build

GitHub Pages publishes the root of the **gh-pages** branch. The [documentation workflow](https://github.com/asabla/stx/actions/workflows/pages.yml) builds and checks the site on main and on pull requests. It has read access only. The repository environment only permits deployment from gh-pages.

Use an authenticated Git checkout and a clean, current main branch. Run the build above from the approved commit. Publish the generated files in a separate worktree. The example uses rsync and a new directory beside this checkout. Only use that new directory as the destination, since obsolete generated files are removed.

```sh
git fetch origin main gh-pages
git worktree add --detach ../stx-public origin/gh-pages
rsync -a --delete --exclude=.git _site/ ../stx-public/
git -C ../stx-public add --all
git -C ../stx-public diff --cached --stat
```

Check the changes. If the output is correct and differs from the live branch, publish it with a Conventional Commit. Do not force a push.

```sh
git -C ../stx-public commit -m "docs(pages): refresh the STX reference and guides"
git -C ../stx-public push origin HEAD:gh-pages
git worktree remove ../stx-public
```

Check the [Pages deployment](https://github.com/asabla/stx/actions) and the [published specification](https://asabla.github.io/stx/spec/). Compare the published ZIP checksum with the release checksum.

## Update the specification

Use an approved STX release. Update the package and its matching checksum together. Keep the release ZIP intact. The build verifies its SHA-256 and the checksums inside it before staging the offline edition, figures, schemas and examples. The delivered snapshot is immutable; its archive links and PDF references preserve their historical destinations.

When changing editions, update the package name in the builder and links in the README and guides. Check that the generated site uses relative paths. Do not edit generated files under `_site`.

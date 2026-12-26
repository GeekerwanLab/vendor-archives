# GeekerwanLab/vendor-archives

Read-only verified mirror of unmodified third-party open-source archives and build toolchains
used by **GLaDiOS** builds, protecting against upstream link rot and hash drift.

## Rules
- **No binary tarballs in Git history**: this repository tracks only `manifest.json` and mirror scripts.
- Actual archives + `SHA256SUMS` are uploaded as **GitHub Release** assets via `scripts/mirror_release.py`.
- **Never** upload Apple Xcode/iOS SDKs, Microsoft VC++ Redist, signed IPAs, provisioning profiles, or game assets.
- **Apple `libmetalirconverter.dylib`**: Proprietary Apple software; omitted from Git repositories and developer build-input templates, and distributed only inside end-user application releases solely for shader conversion under Apple MSC Agreement §2.B.

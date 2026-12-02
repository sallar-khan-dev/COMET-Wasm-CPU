# COMET-Wasm-CPU repository setup

- Owner: `sallar-khan-dev`
- Repository: `COMET-Wasm-CPU`
- Description: CPU-based, density-aware backend selection and constraint-driven admission for multi-tenant machine learning inference using WebAssembly.
- Proposed URL: https://github.com/sallar-khan-dev/COMET-Wasm-CPU
- Default branch: `main`
- Proposed release tag: `v2.0-cpu`
- Visibility: private initially; review permissions and licensing before publication.

Create an empty repository at https://github.com/new with no auto-generated README, ignore file or license. From the extracted `COMET-Wasm-CPU` directory:

```bash
bash scripts/review.sh
git init -b main
git add .
git commit -m "Initial release of COMET-Wasm CPU research artifact"
git remote add origin https://github.com/sallar-khan-dev/COMET-Wasm-CPU.git
git push -u origin main
git tag -a v2.0-cpu -m "COMET-Wasm V2 CPU Research Artifact"
git push origin v2.0-cpu
```

If SSH authentication is configured, use `git@github.com:sallar-khan-dev/COMET-Wasm-CPU.git` instead of the HTTPS remote. These commands assume an empty new remote. The original repository and experimental history are not changed. The new remote is not created by this artifact.

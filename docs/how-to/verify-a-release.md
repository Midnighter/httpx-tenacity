# How-To Verify a Release?

Each release attests that this repository's release workflow built its wheel and source
distribution from a commit on `main`. To check a file from PyPI, download it and verify
it with the [GitHub CLI](https://cli.github.com/), with `VERSION` set to the release:

```sh
pip download --no-deps --only-binary :all: "httpx-tenacity==${VERSION}"
gh attestation verify "httpx_tenacity-${VERSION}-py3-none-any.whl" \
  --repo Midnighter/httpx-tenacity \
  --signer-workflow Midnighter/httpx-tenacity/.github/workflows/release.yml
```

The command exits with status 0 when the file verifies. Add `--format json` to see the
tag and commit it was built from. Releases up to 0.3.0 have no such attestation.

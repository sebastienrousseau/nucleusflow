<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Verifying NucleusFlow Releases

Every NucleusFlow release carries four independent integrity and provenance checks:

1. **Signed Git Tags and Commits** (`KEYS.asc`)
2. **SHA-256 Digest Manifest** (`SHA256SUMS`)
3. **Keyless Sigstore Bundles** (`SHA256SUMS.sigstore.json`, `nucleusflow.cdx.json.sigstore.json`)
4. **SLSA v1.0 Build Provenance Attestations** (`actions/attest-build-provenance`)

## 1. Verify Signed Git Tags and Commits

[`KEYS.asc`](../KEYS.asc) lists the maintainer SSH signing keys in `git`'s `allowedSignersFile` format:

```bash
git -c gpg.ssh.allowedSignersFile=KEYS.asc tag -v v0.0.13
git -c gpg.ssh.allowedSignersFile=KEYS.asc verify-commit HEAD
```

## 2. Verify Archive Checksums

Download the target archive and `SHA256SUMS` from the release page:

```bash
shasum -a 256 -c SHA256SUMS --ignore-missing
```

## 3. Verify Keyless Sigstore Bundle

Release manifests and CycloneDX SBOMs are signed keylessly with GitHub Actions OIDC via Sigstore `cosign`:

```bash
cosign verify-blob \
  --bundle SHA256SUMS.sigstore.json \
  --certificate-identity-regexp 'https://github.com/sebastienrousseau/nucleusflow/.github/workflows/release.yml@refs/tags/v[0-9]+\.[0-9]+\.[0-9]+' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  SHA256SUMS
```

## 4. Verify SLSA Build Provenance

Every release binary archive carries a GitHub-attested SLSA v1.0 provenance bundle verifiable with the GitHub CLI:

```bash
gh attestation verify nucleusflow-0.0.13-x86_64-unknown-linux-musl.tar.gz \
  --repo sebastienrousseau/nucleusflow
```

# Cosign SBOM LicenseRef audit — R016

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Parent:** [R015](AI_UPSTREAM_COSIGN_LICENSE_REF_CROSSWALK_R015.md)  
**Machine-readable record:** [ai_upstream_cosign_sbom_license_ref_audit_r016.json](ai_upstream_cosign_sbom_license_ref_audit_r016.json)

## Result

R016 reads the official Cosign v3.1.7 Linux-amd64 SPDX SBOM's extracted-license metadata to determine whether the artifact itself can resolve the 13 priority-subset LicenseRef tokens identified by R015.

It cannot. The SBOM has 25 `LicenseRef-*` definitions, but every extracted-license text is exactly `NOASSERTION` (11 characters). The priority package records also expose no file-level license mapping in `licenseInfoFromFiles`.

## Exact release artifact

- Release: `sigstore/cosign v3.1.7`.
- Asset: `cosign-linux-amd64_3.1.7_linux_amd64.sbom.json`.
- Asset ID: `896928433`.
- Size: 442,898 bytes.
- SHA-256: `3e66ad087f423164061ff03f85284591c7594ab2f5b610661f84fd111e2fc469`.
- Format/generator: SPDX-2.3 / Anchore Syft 1.57.1.

## Findings

| Scope | Count | Observation |
| --- | ---: | --- |
| SBOM packages | 259 | Complete artifact inventory |
| `hasExtractedLicensingInfos` entries | 25 | All are `LicenseRef-*` definitions in this audit |
| Packages with LicenseRef in conclusion | 16 | The R007 package-level count |
| Mixed `AND` conclusions | 37 | The R007 package-level count |
| Priority-subset LicenseRef tokens | 13 | Across six priority packages |
| Priority-subset extracted text | 13/13 | Exactly `NOASSERTION`, length 11 |
| Priority-subset `licenseInfoFromFiles` | 12/12 | No file-level mapping exposed |

## Priority-subset token families

- `github.com/cyberphone/json-canonicalization`: 1 token.
- `github.com/google/go-github/v88`: 3 tokens.
- `github.com/open-policy-agent/opa`: 1 token.
- `github.com/sigstore/rekor-tiles/v2`: 1 token.
- `github.com/theupdateframework/go-tuf/v2`: 1 token.
- `gitlab.com/gitlab-org/api/client-go/v3`: 6 tokens.

## Interpretation

`LicenseRef-*` values are opaque identifiers here. Because the official SBOM provides `NOASSERTION` rather than extracted license text, it cannot by itself establish whether any token corresponds to a permissive, copyleft, proprietary, notice-bearing or otherwise restricted term. The exact upstream source reviews identify root files, but the SBOM does not connect each opaque token to an exact source component or dependency relationship.

Therefore:

- R015's 13-token worklist remains open.
- Root LICENSE observations do not resolve the opaque tokens.
- No package or candidate is rights-cleared.
- The required next evidence is a reproducible component-to-token mapping using exact source trees, dependency relationships and notice text.

## Qualification boundary

The recorded disposition remains `PENDING` / `LINK_SPEC` / `NONE` / `INCOMPLETE_NOT_CLEARED`. No package was installed, imported, built, executed, enabled or granted credentials.

## Reproducibility and limits

This audit read the official public release SBOM as JSON and inspected its extracted-license and package fields. It did not reinterpret license terms, substitute legal judgment, install Cosign or access Clawmas. The asset digest and release metadata are recorded as evidence; no independent cryptographic verification is claimed here.

# Milestone 3 image handoff

## Status and source

Prepared for issue #260. The four assets are uploaded to the existing private `m3-release` **draft** and have been downloaded again through GitHub's authenticated asset API. Every downloaded byte count and SHA256 matches the local export. The release has not been published and no assessed tag has been created or moved.

Image build/source commit: `769659c4c6c234e63a3b8ed9b003fcb15a3cd6fd` (merged main after #308). Both images contain the same `org.opencontainers.image.revision` value and target `linux/amd64`. This application's code, dependencies, frontend, demo data and deployment configuration match the fully tested #259 candidate. Final assessed tag/SHA must be confirmed after the remaining documentation reviews.

The [deployment assessment](README.md) is supplied by PR #309, which must be reviewed and merged before final sign-off. This handoff does not claim that task #260 is closed or that unpublished links are ready for Canvas.

## Submission links

These are the intended stable links **after publication**; while the release is a draft they are not final working submission links.

- Repository: https://github.com/frostbitcactus/COSC-310-Project
- Project board: https://github.com/users/frostbitcactus/projects/3
- Release: https://github.com/frostbitcactus/COSC-310-Project/releases/tag/m3-release
- Backend: https://github.com/frostbitcactus/COSC-310-Project/releases/download/m3-release/backend-m3.tar
- Frontend: https://github.com/frostbitcactus/COSC-310-Project/releases/download/m3-release/frontend-m3.tar
- Compose: https://github.com/frostbitcactus/COSC-310-Project/releases/download/m3-release/compose.yaml
- Checksums: https://github.com/frostbitcactus/COSC-310-Project/releases/download/m3-release/SHA256SUMS

This repository is private. Each teacher/TA must be able to download using their own authorized GitHub account, without the submitter's browser session or token. The collaborator list includes `Lauraquiroga`; that alone does not establish access for every assessor. Staff access and published browser-download links still need an independent check before these links are submitted. Do not expose the repository or include a personal access token in a download link.

## Archive identities

| Asset | Bytes | SHA256 |
| --- | ---: | --- |
| backend-m3.tar | 56860160 | `3dcc4a9868c4ec8b547e43f9f6d1c1f8e76af1f758c20c055de26840185b68b2` |
| frontend-m3.tar | 28613120 | `976883393e687320ca96a8f8611f2ccb5c5184632885d2b47326557fca7e708a` |
| compose.yaml | 1234 | `cf8641ed013110bd1847417167b8c1cfd52c2255364189a62d5408509f4a4cdf` |

`SHA256SUMS` contains the hashes above. It is uploaded beside the two archives and matching Compose file; the binaries are not committed to Git.

| Image tag | Loaded image ID | Platform |
| --- | --- | --- |
| `pakd-lunch-backend:m3` | `sha256:ff3887bb2a9ace6ba812ff74bbaaf8bc02e345a156263a1a3a748d472113c4e6` | linux/amd64 |
| `pakd-lunch-frontend:m3` | `sha256:bcf5bd7da3e641d5bcec4f5c7642a7847850629b20dba70a1440e2286f9ed5de` | linux/amd64 |

## Run the supplied files

Place both archives and `compose.yaml` in one folder. With Docker Desktop running Linux containers:

```bash
docker load -i backend-m3.tar
docker load -i frontend-m3.tar
docker compose -f compose.yaml up --no-build -d --wait
```

Open http://localhost:8080/app/ and http://localhost:8080/docs. Demo credentials and five walkthroughs are in the deployment assessment. Compose contains the local demonstration signing key, internal backend connection, health dependency and named data volume. No source checkout, application installs, rebuilds or configuration edits are required for this startup.

## Verification recorded

- Both exported archives loaded successfully; image tags, `linux/amd64` platform and source revision labels matched.
- Fresh standalone Compose deployment from the supplied `compose.yaml` passed health, frontend/API-doc access and all five packaged account logins.
- The rebuilt packaged backend passed **1,102 tests**, with one existing dependency deprecation warning. The identical frontend tree passed **100 tests**.
- The matching application/configuration tree passed all five required workflows, a real injected checkout write failure, permissions, read-only reports and all-seven-file persistence across restart and normal down/up. Full details are in #309.
- All four uploaded assets were downloaded through the authenticated GitHub API and verified against local sizes and SHA256 values. This proves uploaded artifact integrity; it does not prove assessor account access or final published URL access.

## Required before closing #260

- [ ] Required team reviews and #259 sign-off are complete.
- [ ] Final approved assessed commit/tag is selected and its application/configuration tree matches these images; repeat affected checks or rebuild if it changes.
- [ ] Kamso approves publishing the existing release and creating its assessed tag.
- [ ] Published browser-download URLs work for the teaching team using their own account/session.
- [ ] Final release URL, assessed full SHA and both image links are entered in the submission handoff/PDF.
- [ ] The reviewed #260 PR is integrated after these requirements are met.

Keep this issue open until those checks are complete. No merges or branch deletions are part of this preparation.

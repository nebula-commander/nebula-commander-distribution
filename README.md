# Nebula Commander distribution

Assembles and publishes releases of the Nebula Commander device software:

- `installer/windows/`: WiX MSI (service + app today; split into two MSIs plus a setup bootstrapper is planned)
- `packaging/repo/`: signed apt and rpm repository, and the signed auto-update manifest
  served at https://pkgs.nebulacommander.com
- `docs/update-signing.md`: how the update manifest is signed

Inputs are release assets of `nebula-commander-service` (ncclient binaries, deb/rpm service
packages, `ncclient-service.exe`) and the app repos (`nebula-commander-app-windows`,
`nebula-commander-app-linux`).

## Status (transitional)

Extracted from `nebula-commander` at v0.9.2 (tag `baseline/v0.9.2`). The publish workflow is
**not yet re-wired**: it still triggers on a workflow in the old monorepo and reads release
assets from this repo. Pending work: trigger via `repository_dispatch` from the component repos,
download assets from their releases, per-component manifest entries, signed downloads index,
split MSIs and the bootstrapper, and a bridge release in the old repo for 0.9.x clients (their
update allowlist only accepts the old repo's release URLs).

Licensed GPL-3.0-or-later, see `LICENSE`.

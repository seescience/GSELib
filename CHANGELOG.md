# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.9] - 2026-12-18

### Added

- Added utils subpackage with sysinfo for OS/architecture properties
- Added current hostname and username to sysinfo
- Added a cross-platform file locking with a context manager
- Added IOC process management using procServ/GNU Screen as backend
- Added converters subpackages with convert subcommand
- Added hdf5 dataset lookup and a frame reader protocol
- Added CBF Converter
- Added TIF converter

## [0.1.8] - 2026-10-19

### Added

- Added logbook entry on the README table with link to logbook docs

### Changed

- Changed root repository from GSECARS to SEESCIENCE

## [0.1.7] - 2026-10-06

### Added

- Added logbook in Google docs using the google API
- Added logbook tests
- Added logbook docs

### Changed

- Changed deps.py to use the distribution name to check if a package is installed

## [0.1.6] - 2026-09-30

### Added

- Added groups parameter to create_user for automatic group assignment

## [0.1.5] - 2026-09-30

### Changed

- Changed --send-welcome-email with --generate-password for user:add compatibility

## [0.1.4] - 2026-09-30

### Changed

- Changed user:list to parse plain text output instead of --output=json

## [0.1.3] - 2026-09-30

### Added

- Added list_users and create_user with welcome email support

## [0.1.2] - 2026-09-30

### Fixed

- Fixes files_external:create user flags and add applicable user/group support via files_external:applicable

## [0.1.1] - 2026-09-30

### Changed

- Docs deployment switched from `ghp-import` + `gh-pages` branch to GitHub Actions (`upload-pages-artifact` + `deploy-pages`)
- Publish workflow switched from `pypa/gh-action-pypi-publish` to `uv publish --trusted-publishing`

### Removed

- `ghp-import` from docs dependency group

## [0.1.0] - 2026-09-30

### Changed

- LICENSE to License.txt
- Switched to packaging with Hatchling, uv, and versions from git tags
- Updated pre-commit hooks for Ruff
- Updated README
- Updated .gitignore

### Added

- GitHub Actions to run pytest on push and pull requests to the main branch, with mock cli test
- Contribution guide
- Changelog file
- Added deps.py as a way to check for installed dependency groups
- Cloud module with Nextcloud support (`gselib[cloud]`) — REST API client (`NextcloudClient`) and `occ` runner (`NextcloudOCC`) for managing external storage and shares
- CLI subcommand `gselib cloud nextcloud` for storage and share management via flags or environment variables
- Tests for the cloud module (client, OCC runner, and CLI dispatch)
- CI matrix extended to macOS and Windows
- GitHub Actions workflow to publish to PyPI on new version tags

### Fixed

- Version removed from CLI arguments and shown in the description instead

### Removed

- maps.py (no longer supported)
- paths.py (no longer supported)
- trajectory.py (no longer supported)
- version.py (no longer supported)
- .static-version (no longer supported)

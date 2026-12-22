# Changelog

Notable changes to this role. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## Unreleased

### Changed

- Documentation only. The onboarding steps name the portal's "Windows 10 and 11" entry, which is where the Group Policy package is now. "What to expect" lists the five alerts a run over WinRM raised in a tenant, and "Testing" records that the Windows alert and the onboarding playbook are confirmed.

## 0.2.0 - 2026-12-22

### Added

- `examples/client-analyzer.yml` and `just client-analyzer`, which run Microsoft's MDE Client Analyzer on Windows and Linux devices and bring each result zip back to the control node.

The role itself is unchanged from 0.1.0.

## 0.1.0 - 2026-12-22

### Added

- The role. It checks that a Windows or Linux device is onboarded to Microsoft Defender for Endpoint, and to the expected organisation when one is given, then runs Microsoft's detection test on it: the command from Run a detection test on Windows, and the EDR detection test script on Linux.
- The Linux package is pinned by SHA-256 to the one that was reviewed, and the role refuses any other file.
- `examples/onboard-windows.yml`, which onboards Windows devices with a tenant's onboarding script.

This is a 0.x release because the alert itself has not yet been confirmed in a tenant. The Linux path is tested in Molecule with stand-ins, and the Windows checks have been run against a Windows 11 device.

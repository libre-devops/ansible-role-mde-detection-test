<div align="center">
  <a href="https://libredevops.org">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://libredevops.org/assets/libre-devops-white.png">
      <img alt="Libre DevOps" src="https://libredevops.org/assets/libre-devops-black.png" width="300">
    </picture>
  </a>
</div>

# Ansible Role: Microsoft Defender for Endpoint detection test

Raises Microsoft's harmless detection test alert on a Windows or Linux device that is onboarded to Microsoft Defender for Endpoint, so you can test a security operations pipeline end to end with a real alert.

[![CI](https://github.com/libre-devops/ansible-role-mde-detection-test/actions/workflows/ci.yml/badge.svg)](https://github.com/libre-devops/ansible-role-mde-detection-test/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/libre-devops/ansible-role-mde-detection-test?sort=semver&label=release)](https://github.com/libre-devops/ansible-role-mde-detection-test/releases/latest)
[![Galaxy](https://img.shields.io/badge/galaxy-libre__devops.mde__detection__test-EE0000?logo=ansible&logoColor=white)](https://galaxy.ansible.com/ui/standalone/roles/libre_devops/mde_detection_test/documentation/)
[![Licence](https://img.shields.io/github/license/libre-devops/ansible-role-mde-detection-test)](./LICENSE)

---

## What it does

| Step | Windows | Linux |
|---|---|---|
| Checks the device is onboarded | Onboarding state `1` in the registry and the `Sense` service running | `mdatp health` reports an organisation and `licensed: true` |
| Checks the organisation, when you give one | The organisation id in the registry | `mdatp health --field org_id` |
| Runs Microsoft's test | The command from [Run a detection test](https://learn.microsoft.com/en-us/defender-endpoint/run-detection-test) | The script from Microsoft's [EDR detection test](https://learn.microsoft.com/en-us/defender-endpoint/edr-detection) package |
| Cleans up | Stops the PowerShell process the command leaves open | Removes the downloaded package |

The role runs nothing on a device that is not onboarded, or that reports to a different organisation than the one you expect.

## Contents

- [Requirements](#requirements)
- [Supported platforms](#supported-platforms)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Onboarding a Windows device first](#onboarding-a-windows-device-first)
- [Collecting a Client Analyzer result](#collecting-a-client-analyzer-result)
- [Role variables](#role-variables)
- [The result](#the-result)
- [What the test does on a device](#what-the-test-does-on-a-device)
- [What to expect](#what-to-expect)
- [Testing](#testing)
- [Developing](#developing)
- [Releasing](#releasing)
- [Sources](#sources)

## Requirements

| What | Detail |
|---|---|
| Control node | `ansible-core` 2.16 or later. |
| Collections | `ansible.windows`, for Windows devices. |
| Windows devices | Onboarded to Defender for Endpoint, and reached over WinRM or SSH with an account that has administrator rights. WinRM needs `pywinrm` on the control node. |
| Linux devices | Onboarded, with `become: true`, Python 3 and `bash`. HTTPS to `aka.ms` and `download.microsoft.com` for the test package. |
| Licence | Defender for Endpoint for the device. Microsoft 365 E5 covers Windows 10 and 11 devices. Servers need their own licence, such as Defender for Servers. |

## Supported platforms

| Platform | Tested |
|---|---|
| Windows 10 and 11, Windows Server | By hand, against a Windows 11 device. See [Testing](#testing). |
| RHEL 9 and compatible distributions | Molecule |
| Debian 12 | Molecule |
| Ubuntu 24.04 | Molecule |

## Installation

```bash
ansible-galaxy role install libre_devops.mde_detection_test
ansible-galaxy collection install ansible.windows   # Windows devices only
```

To install from GitHub pinned to a release tag, use [`examples/requirements.yml`](./examples/requirements.yml).

## Quick start

```yaml
- name: Microsoft Defender for Endpoint detection test
  hosts: all
  roles:
    - role: libre_devops.mde_detection_test
      vars:
        mde_detection_test_expected_org_id: 00000000-0000-0000-0000-000000000000
```

Set `mde_detection_test_expected_org_id` to your tenant's organisation id (Microsoft Defender portal, Settings, Microsoft Defender XDR, Account). The test then runs only on devices onboarded to your tenant, so a mistake in the inventory cannot raise an alert somewhere else.

[`examples/inventory.example.ini`](./examples/inventory.example.ini) shows a Windows device over SSH and a Linux server. Linux hosts need `ansible_become=true`.

## Onboarding a Windows device first

[`examples/onboard-windows.yml`](./examples/onboard-windows.yml) onboards Windows devices with your tenant's onboarding script and waits until each one reports as onboarded.

1. In the Microsoft Defender portal, open Settings, Endpoints, Onboarding.
2. Under "Step 1: Select an operating system", choose "Windows 10 and 11". The entry "Windows" opens the Defender deployment tool, which offers no Group Policy package.
3. For "Deployment method", choose "Group Policy" and download the package. Its script, `WindowsDefenderATPOnboardingScript.cmd`, runs without a prompt. The script from the "Local Script" package waits for a key press.
4. Unzip the package and run the playbook:

```bash
just onboard-windows inventory.ini /secure/WindowsDefenderATPOnboardingScript.cmd
```

The onboarding script holds a secret of your tenant. Keep it out of version control. The playbook copies it to the device, runs it and removes it.

On Linux, [libre_devops.mde_linux](https://github.com/libre-devops/ansible-role-mde-linux) installs and onboards the agent.

## Collecting a Client Analyzer result

[`examples/client-analyzer.yml`](./examples/client-analyzer.yml) runs Microsoft's [MDE Client Analyzer](https://learn.microsoft.com/en-us/defender-endpoint/overview-client-analyzer) on each device and brings the result zip back to the control node. The analyzer checks the device's sensor, its connections to Microsoft and its configuration, and it runs before or after onboarding.

```bash
just client-analyzer inventory.ini /secure/results
```

| Platform | What runs | Result |
|---|---|---|
| Windows | Microsoft's package, downloaded to the device and started with `MDEClientAnalyzer.cmd -r` | `<host>-MDEClientAnalyzerResult.zip` |
| Linux | The support tool that ships with the agent from version 101.25082.0000, as root: `MDESupportTool -d` | `<host>-<date and time>_output.zip` |

`-r` is the analyzer's unattended mode, the one Microsoft's own `RemoteMDEClientAnalyzer.cmd` uses. In that mode the analyzer records its licence terms as accepted by the administrator who started it, in that account's registry (`HKCU:\Software\Microsoft\CESDiagnosticTools`). The playbook leaves that record on the device and removes everything else. The analyzer also runs Sysinternals PsExec, which an attack surface reduction rule can block.

A result holds device names, addresses and, on an onboarded device, your tenant's organisation id. Keep the results out of version control.

## Role variables

| Variable | Default | Purpose |
|---|---|---|
| `mde_detection_test_platform` | `auto` | `windows`, `linux`, or `auto` to decide from the gathered facts. |
| `mde_detection_test_require_onboarded` | `true` | Stop with an error when the device is not onboarded. `false` skips the test and says so. |
| `mde_detection_test_expected_org_id` | `""` | The organisation id the device must report to. Empty skips the check. |
| `mde_detection_test_windows_command` | Microsoft's command | The Windows detection test command. |
| `mde_detection_test_windows_linger` | `20` | Seconds before the role stops the PowerShell process the command leaves open. |
| `mde_detection_test_linux_package_url` | `https://aka.ms/MDE-Linux-EDR-DIY` | Where the Linux test package comes from. |
| `mde_detection_test_linux_script` | `mde_linux_edr_diy.sh` | The script inside the package. |
| `mde_detection_test_linux_package_sha256` | `dfddb5a5...8b210f73` | The SHA-256 the package must have. The full value is in [`defaults/main.yml`](./defaults/main.yml). |
| `mde_detection_test_linux_timeout` | `300` | Seconds the Linux script may run. |

## The result

The role leaves a dictionary in `mde_detection_test_result` and prints it.

| Key | Value |
|---|---|
| `device` | The device's own name. |
| `platform` | `windows` or `linux`. |
| `onboarded` | Whether the device is onboarded. |
| `ran` | Whether the test ran. |
| `started_utc` | When the test started, in UTC. Use it to find the alert. |
| `test` | Which of Microsoft's tests ran. |
| `expect` | What Microsoft says to expect. |

## What the test does on a device

### Windows

The role runs this command, from Microsoft's page, under `cmd.exe`:

```text
powershell.exe -NoExit -ExecutionPolicy Bypass -WindowStyle Hidden $ErrorActionPreference = 'silentlycontinue';(New-Object System.Net.WebClient).DownloadFile('http://127.0.0.1/1.exe', 'C:\\test-MDATP-test\\invoice.exe');Start-Process 'C:\\test-MDATP-test\\invoice.exe'
```

It asks PowerShell to download a file from the device's own address and start it. Nothing listens on that address and the folder does not exist, so nothing is downloaded, written or started. Defender for Endpoint detects the attempt.

The command tells PowerShell to stay open. Windows starts the process itself, so it does not depend on the Ansible connection, and the role stops it after `mde_detection_test_windows_linger` seconds.

### Linux

The role downloads Microsoft's package, checks its SHA-256, and runs its script with `bash`. The script, as reviewed on 22 December 2026:

| Step | What the script does |
|---|---|
| 1 | Installs `zip` and `curl` with the package manager if either is missing. |
| 2 | Creates seven empty example files in a temporary directory. |
| 3 | Zips them into `/tmp/staging.zip`. |
| 4 | Uploads the archive to `file.io`, a public file-sharing service. |
| 5 | Removes the archive and the example files, and removes `zip` or `curl` if it installed them. |

The archive holds only the empty files the script made. It is still an upload to a third-party service, so check that your organisation allows it before you run the test. Install `zip` and `curl` first if you do not want the script to install and remove packages.

Microsoft publishes no checksum for the package. The default `mde_detection_test_linux_package_sha256` is the checksum of the package that was reviewed, and the role refuses any other file. When Microsoft changes the package, read the new script, then set its checksum.

For the antivirus (EICAR) test on Linux, use [libre_devops.mde_linux_checks](https://github.com/libre-devops/ansible-role-mde-linux-checks).

## What to expect

| Platform | Microsoft says |
|---|---|
| Windows | "a new alert appears in the Microsoft Defender portal for the onboarded device in about 10 minutes" |
| Linux | "After a few minutes, a detection should be raised" |

A newly onboarded device takes several minutes to appear in the device inventory. Run the test after it has.

Alert tuning rules in the Defender portal can resolve or hide a test alert before it becomes an incident. If the alert appears and no incident follows, look under Settings, Microsoft Defender XDR, Alert tuning.

### What a run over WinRM raised

On 22 December 2026 the role was run over WinRM against a Windows 11 device (24H2), 74 seconds after `examples/onboard-windows.yml` had onboarded it. Defender raised one incident 79 seconds after the test command ran. It held five alerts:

| Alert | Severity |
|---|---|
| [Test Alert] Suspicious Powershell commandline | Informational |
| Suspicious remote PowerShell execution | Medium |
| Suspicious WMI activity initiated remotely | Medium |
| Suspicious process executed PowerShell command | Medium |
| Suspicious remote activity | High |

The first is Microsoft's test alert. The other four are Defender's detections of how the test was run: PowerShell over WinRM, and a process started through WMI from a remote session. Expect them when the role runs over WinRM, and expect the incident to take the highest severity among them, here High.

## Testing

Molecule runs the Linux path in containers. A container cannot be onboarded to Defender for Endpoint, so `mdatp` and Microsoft's package are replaced with stand-ins: one that answers as an onboarded or a not-onboarded device, and one that only records that it ran.

| Scenario | What it proves |
|---|---|
| `default` | On an onboarded device the role downloads the package, checks its checksum, runs the script as root under `bash` and removes what it downloaded. |
| `refusals` | The role stops, or skips when asked to, on a device that is not onboarded, has no licence, has no agent, reports to another organisation, or is served a package with a different checksum. The script runs in none of them. |

The Windows path has no container test. Its checks, and its refusal of a device that is not onboarded, have been run against a Windows 11 device over WinRM and over SSH.

The client analyzer example has been run against a Windows 11 device over WinRM, before and after it was onboarded, and against an AlmaLinux 9 device over SSH that was not onboarded. Each run brought back a result zip and left the analyzer's folder removed.

On Windows the alert has been confirmed in a tenant: see [What a run over WinRM raised](#what-a-run-over-winrm-raised). `examples/onboard-windows.yml` onboarded the same device first, with a Group Policy package, in 39 seconds. On Linux the alert has not yet been confirmed in a tenant.

## Developing

You need [uv](https://docs.astral.sh/uv/), [just](https://github.com/casey/just) and [podman](https://podman.io/). CI runs the same recipes.

| Recipe | What it does |
|---|---|
| `just deps` | Installs the pinned Python tools (`uv.lock`) and the collections into `.ansible/`. |
| `just lint` | `yamllint`, `ansible-lint` on the production profile, and `zizmor`. |
| `just test [scenario] [platform]` | A Molecule scenario: `default` or `refusals`. `just test default rhel9`. |
| `just converge <scenario> <platform>` | Runs a scenario and leaves the container, pass or fail. `just login` opens a shell in it. |
| `just live <inventory> [args]` | Runs [`examples/playbook.yml`](./examples/playbook.yml) against real devices. |
| `just onboard-windows <inventory> <script> [args]` | Runs [`examples/onboard-windows.yml`](./examples/onboard-windows.yml) with your tenant's onboarding script. |
| `just client-analyzer <inventory> <folder> [args]` | Runs [`examples/client-analyzer.yml`](./examples/client-analyzer.yml) and keeps each result zip in the folder. |

## Releasing

1. Move the Unreleased entries in [`CHANGELOG.md`](./CHANGELOG.md) under the new version.
2. Run `just release 1.2.3`. It tags the commit and pushes the tag.
3. The Release workflow creates the GitHub release, imports the tag into Galaxy and installs it back from Galaxy to check. It needs the `GALAXY_API_KEY` secret from the libre-devops organisation.

## Sources

- [Run a detection test on a device](https://learn.microsoft.com/en-us/defender-endpoint/run-detection-test)
- [EDR detection test](https://learn.microsoft.com/en-us/defender-endpoint/edr-detection)
- [Onboard Windows devices using Group Policy](https://learn.microsoft.com/en-us/defender-endpoint/configure-endpoints-gp)
- [Deploy Defender for Endpoint on Linux manually](https://learn.microsoft.com/en-us/defender-endpoint/linux-install-manually)
- [Run the client analyzer on Windows](https://learn.microsoft.com/en-us/defender-endpoint/run-analyzer-windows)
- [Run the client analyzer on Linux](https://learn.microsoft.com/en-us/defender-endpoint/run-analyzer-linux)

## Licence

[MIT](./LICENSE).

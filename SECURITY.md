# Security policy

## Reporting a vulnerability

Report vulnerabilities in this role privately, through [GitHub's private vulnerability reporting](https://github.com/libre-devops/ansible-role-mde-detection-test/security/advisories/new). Do not open a public issue.

## What the role does to a device

| Step | Effect |
|---|---|
| Checks | Read only. On Windows: the onboarding state and organisation id in the registry, the `Sense` service, and whether the connection is elevated. On Linux: `mdatp health`. |
| Windows test | Starts `cmd.exe` and PowerShell with Microsoft's command, which tries to download a file from the device's own address. Nothing is downloaded, written or started. The role stops the processes afterwards. |
| Linux test | Downloads Microsoft's package from `aka.ms`, checks its SHA-256 and runs its script as root. The script installs `zip` and `curl` if they are missing, uploads an archive of seven empty files to `file.io`, then removes what it created and installed. |
| Onboarding example | Copies your tenant's onboarding script to the device, runs it and removes it. |
| Client analyzer example | On Windows, downloads Microsoft's analyzer to the device and runs it unattended, which records its licence terms as accepted in the registry of the account that ran it (the record stays) and runs Sysinternals PsExec. On Linux, runs the support tool that ships with the agent, as root. Copies the result zip to the control node and removes it from the device. |

The test raises a real alert in your tenant. Tell whoever watches the alerts before you run it.

Set `mde_detection_test_expected_org_id` so the test runs only on devices that report to your tenant.

The Linux script comes from Microsoft and is not part of this repository. The role pins it by checksum to the version that was reviewed. Read the script yourself before you run it on servers that matter, and check that an upload to `file.io` is allowed where you work.

## Client analyzer results

A result zip holds device names, addresses, installed software and, on an onboarded device, your tenant's organisation id. Treat it as you would a support bundle, and keep it out of version control.

## Secrets

A tenant's onboarding package holds a secret. Never commit one. The onboarding example hides the copy and the run from Ansible's output with `no_log`, and `.gitignore` leaves out the package's usual file names.

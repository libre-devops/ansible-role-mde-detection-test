# Contributing

Issues and pull requests are welcome. Open an issue first for anything large, so we can agree the approach before you write it.

## Set up

You need [uv](https://docs.astral.sh/uv/), [just](https://github.com/casey/just) and [podman](https://podman.io/). Then:

```bash
just deps      # pinned Python tools and the collections
just lint      # yamllint, ansible-lint (production profile), zizmor
just test default rhel9
just test refusals rhel9
```

`just` on its own lists every recipe.

## Rules

- Every variable is in `defaults/main.yml`, `meta/argument_specs.yml` and the README variables table, with the same default and description in all three.
- Internal variables start with `__mde_detection_test_` and are set or registered in tasks.
- **Check first, then act.** Nothing may run on a device before the role has confirmed it is onboarded and, when an organisation id is given, that it reports to that organisation. A new way to refuse gets a case in the `refusals` scenario.
- **Only Microsoft's documented tests.** The role runs what Microsoft's pages tell an administrator to run, and the README says what each test does on a device. It does not invent detections.
- **No tenant data.** Organisation ids, device ids and onboarding packages never go into the repository. The tests use made-up values.
- Docs and comments are in British English.

## Commits and releases

Write commit subjects in the imperative, wrapped at 72 characters. Add an entry under Unreleased in `CHANGELOG.md`.

Maintainers release with `just release 1.2.3`, which tags and pushes. The Release workflow then creates the GitHub release and imports the tag into Galaxy.

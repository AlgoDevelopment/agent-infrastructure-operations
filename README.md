# agent-infrastructure-operations

The shared tools that AlgoDevelopment's repositories use. The tools themselves are generic and live in [Level5Factory/common-agent-infrastructure-operations](https://github.com/Level5Factory/common-agent-infrastructure-operations). This repository chooses the ones that are used here, at one commit. Public workflows that belong to AlgoDevelopment alone go here too, when one is needed.

Looking for tools for your own repositories? Use the common repository. It has more of them, and its guides.

## What is used

| Action | What it does | Guide |
| --- | --- | --- |
| `actions/release` | Checks that a pull request leaves every part ready to release, and makes the releases after it merges | [release](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/release.md) |
| `actions/branch-cleanup` | Deletes branches that are done with | [branch clean-up](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/branch-cleanup.md) |
| `actions/main-guard` | Opens an issue when a push reaches the main branch without a merged pull request | [main guard](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/main-guard.md) |
| `actions/review` | Has Claude look for the reason why a pull request must not merge | [review and merge](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/review-and-merge.md) |
| `actions/merge` | Merges a pull request once every check has passed. The workflow names a check for each of six kinds, and starts this action after a review that approves. Large changes, and files that only a person may merge, stay open | [review and merge](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/review-and-merge.md) |

The guides describe the newest version of the common tools, which can be ahead of the one in use here. A setting that is not in the `action.yml` here does nothing.

Each action only calls the common one of the same name and hands on its settings. A workflow uses it like this:

```yaml
- uses: AlgoDevelopment/agent-infrastructure-operations/actions/branch-cleanup@main
```

[`openwiki/`](openwiki/quickstart.md) explains how to use an action, which settings decide, how a new version reaches its users, and what a failed test means. It is written from the files here with the [common tool](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/documentation.md), so it is not edited by hand.

`common/` is the common repository as a submodule, for running a tool by hand. GitHub Actions does not download submodules, so the actions name the same commit themselves.

## Change it

- **Take a newer version:** `python3 common/tools/pins.py set common main` moves the submodule and every action together. Read what changed there first.
- **Use another tool:** add `actions/<name>/action.yml` like the ones here, and a row above.
- **Keep the wiki true:** after a change of something that its pages describe, bring them level with the same tool.
- **Test:** `python3 common/tools/pins.py check common` and `python3 -m pytest -q tests`, which needs pytest and PyYAML.

A change to an action or a workflow reaches every repository that names `main` as soon as it merges. A person merges such a change.

## Licence

Licensed under either of

- the Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE)), or
- the MIT licence ([LICENSE-MIT](LICENSE-MIT)),

at your option (SPDX: `MIT OR Apache-2.0`).

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in the work by you, as defined in the Apache-2.0 licence, shall be dual licensed as above, without any additional terms or conditions.

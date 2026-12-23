# agent-infrastructure-operations

The shared tools that AlgoDevelopment's repositories use. The tools themselves are generic and live in [Level5Factory/common-agent-infrastructure-operations](https://github.com/Level5Factory/common-agent-infrastructure-operations). This repository chooses the ones that are used here, at one commit. Public workflows that belong to AlgoDevelopment alone go here too, when one is needed.

Looking for tools for your own repositories? Use the common repository. It has more of them, and its guides.

## What is used

| Action | What it does | Guide |
| --- | --- | --- |
| `actions/release` | Checks that a pull request leaves every part ready to release, and makes the releases after it merges | [release](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/release.md) |
| `actions/branch-cleanup` | Deletes branches that are done with | [branch clean-up](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/branch-cleanup.md) |
| `actions/main-guard` | Opens an issue when a push reaches the main branch without a merged pull request | [main guard](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/main-guard.md) |

The guides describe the newest version of the common tools, which can be ahead of the one in use here. A setting that is not in the `action.yml` here does nothing.

Each action only calls the common one of the same name and hands on its settings. A workflow uses it like this:

```yaml
- uses: AlgoDevelopment/agent-infrastructure-operations/actions/branch-cleanup@main
```

## Checks, review and merge

Two whole workflows are for public repositories, where GitHub's runners cost nothing:

| Workflow | What it does |
| --- | --- |
| `shared-checks.yml` | Runs [six kinds of check](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/checks.md), and one for the documentation |
| `shared-review-and-merge.yml` | Has Claude [review](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/review-and-merge.md) a pull request once its checks have passed, and merges it by rebase if the review approves |

This repository calls them too: copy [`checks.yml`](.github/workflows/checks.yml), [`review-and-merge.yml`](.github/workflows/review-and-merge.yml) and [`land.toml`](.github/land.toml), and in the workflows put `AlgoDevelopment/agent-infrastructure-operations/.github/workflows/...@main` in place of `./.github/workflows/...`. The job that calls the checks has to be named `checks`. The review needs the secret `ANTHROPIC_API_KEY`, and the settings of the repository have to allow merging by rebase.

A pull request from a fork gets the checks and nothing else: no key, no review and no merge. A person looks at it.

A merge by the workflow starts no other workflow, because GitHub does not let it. So the branch clean-up, the checks and the tests here also run once a day. In your repository, give a timer too to each workflow that waits for a push to the main branch or for a closed pull request, such as the one that makes releases. A run by a timer brings no data about a push or a pull request, so its jobs have to work without them. Keep each timer out of the files that check a pull request, as [`daily.yml`](.github/workflows/daily.yml) does here: GitHub disables a workflow with a timer after 60 days without activity in a public repository, and the checks of your next pull request must run all the same. If you copy that file, take out its job `test`, unless you have a `test.yml` that it can call. `main-guard` needs no timer: it looks for a push that came without a merged pull request, and it works only on a push.

If the workflow cannot review, for example because the credit is used up, or if GitHub refuses its merge, the agent that opened the pull request does it from its session with [`common/tools/land.py`](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/land.md).

[`openwiki/`](openwiki/quickstart.md) explains how to use an action, which settings decide, how a new version reaches its users, and what a failed test means. It is written from the files here with the [common tool](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/documentation.md), so it is not edited by hand.

`common/` is the common repository as a submodule, for running a tool by hand. GitHub Actions does not download submodules, so the actions name the same commit themselves.

## Change it

- **Take a newer version:** `python3 common/tools/pins.py set common main` moves the submodule, every action and the shared workflows together. Read what changed there first.
- **Use another tool:** add `actions/<name>/action.yml` like the ones here, and a row above.
- **Keep the wiki true:** after a change of something that its pages describe, bring them level with the same tool.
- **Test:** `python3 common/tools/pins.py check common` and `python3 -m pytest -q`, which needs pytest and PyYAML.

A change to an action or a workflow reaches every repository that names `main` as soon as it merges.

## Licence

Licensed under either of

- the Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE)), or
- the MIT licence ([LICENSE-MIT](LICENSE-MIT)),

at your option (SPDX: `MIT OR Apache-2.0`).

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in the work by you, as defined in the Apache-2.0 licence, shall be dual licensed as above, without any additional terms or conditions.

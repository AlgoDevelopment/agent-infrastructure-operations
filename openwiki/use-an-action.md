---
id: use-an-action
type: guide
title: Use an action
description: A full example, and for each action the events that start it, the permissions it needs and the checkout it expects.
tags: [actions, how-to]
links:
  - rel: relates-to
    to: settings
  - rel: relates-to
    to: new-version
  - rel: relates-to
    to: shared-workflows
verified:
  - by: openwiki/0.11.0
    at: 2026-12-23T01:55:11.072Z
sources:
  - id: openwiki-source-65dec6a1179b563fe4ec5c30
    resource: repo://.github/workflows/branch-cleanup.yml
  - id: openwiki-source-000f8c9ad39ddee7fb4eaadc
    resource: repo://actions/branch-cleanup/action.yml
  - id: openwiki-source-938a601885d5545373e6223c
    resource: repo://actions/main-guard/action.yml
  - id: openwiki-source-8cb50fa1b2bbd96c772c8bb3
    resource: repo://actions/release/action.yml
  - id: openwiki-source-1e05170d3da9cee8a9f9f382
    resource: repo://common/examples/release.yml
generated: { by: "coding-agent", at: "2026-12-22T13:36:11.390Z" }
---

# Use an action

An action here is one step of a job. The workflow around it is yours: it says when the job runs, what it may do and what is checked out first. This page gives those three for each action. To have pull requests checked, reviewed and merged, you need no action from here: two whole workflows do it, and [Check, review and merge](shared-workflows.md) describes them.

## A full example

This workflow deletes branches that are done with. It is what this repository uses for itself, with `dry-run` added and the action named from outside:

```yaml
name: branch clean-up

on:
  pull_request:
    types: [closed]
  schedule:
    - cron: "23 4 * * *"
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: branch-cleanup

jobs:
  tidy:
    # a pull request from a fork gets a token that may delete nothing
    if: github.event_name != 'pull_request' || github.event.pull_request.head.repo.full_name == github.repository
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write
      issues: read
      pull-requests: read
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          ref: ${{ github.event.repository.default_branch }}
          fetch-depth: 0 # zizmor: ignore[artipacked] -- it deletes with the credentials
      - uses: AlgoDevelopment/agent-infrastructure-operations/actions/branch-cleanup@main
        with:
          dry-run: "true"
```

With `dry-run` the log lists every branch and what would happen to it, and nothing is deleted. When the list is right, take that line out together with the `with:` above it, because GitHub refuses an empty `with:`.

Keep the daily run, because a closed pull request does not start all of the work. A merge by the shared workflow starts no other workflow, and for a pull request from a fork the job is skipped. And a branch whose pull request closed without a merge goes only later, once its last commit is more than 30 days old. In a public repository, GitHub disables this workflow after 60 days without activity, and then a closed pull request does not start it either. Enable it again on the page Actions.

## What each action needs

| Action | Runs on | Permissions of the job | Checkout before it |
| --- | --- | --- | --- |
| `release`, to check | a pull request | `contents: read` | the whole history (`fetch-depth: 0`) |
| `release`, to release | a push to the main branch, a timer, by hand | `contents: write` | the whole history |
| `branch-cleanup` | a closed pull request, a timer, by hand | `contents: write`, `issues: read`, `pull-requests: read` | the default branch with the whole history |
| `main-guard` | a push to the main branch | `contents: read`, `pull-requests: read`, `issues: write` | none |

`release` decides from the event whether it checks or releases, so the same step stands in both jobs. On a pull request it checks. On any other event it releases, and fails if the branch is not the main branch. It needs a settings file, which [Settings that decide](settings.md) describes.

If the shared workflow merges your pull requests, its push to the main branch starts no release, because a merge by a workflow starts no other workflow. So start the job that releases with a timer or by hand as well. Put it in a workflow file of its own, apart from the job that checks a pull request: in a public repository, GitHub disables a workflow with a timer after 60 days without activity, and the check would stop with it. In the example of the common repository both jobs are in one file, and the one that releases has a condition under `if` that allows only a push. Take that condition out of your copy. A release that is made already is not made again.

The common repository has a complete example of each workflow in its folder `examples/`. **Take the example at the commit that is in use here, not the one on its main branch.** You get it in `common/examples/` after `git submodule update --init`, and on GitHub when you open the folder `common` of this repository. The main branch there can be newer than the actions here. An action drops a setting that it does not know, and GitHub only warns about it, so a step can do something else than the example says. In your copy, put the action from here in place of the common one, and compare each setting with the `action.yml` here.

## Three rules for all of them

- **The token comes by itself.** Each action takes the job's own token unless you give another one. So if GitHub refuses something, look first at the permissions of the job.
- **Give a job only what it needs.** Set `contents: read` for the whole workflow and more for the one job, as in the example.
- **Never use `pull_request_target`.** It can run the commands of a stranger's change with your token.

## Which version you get

`@main` takes whatever this repository has on its main branch when the job starts. To choose for yourself, name a full commit of this repository instead. That fixes the tool as well, because each action names its commit. [How a new version reaches its users](new-version.md) says what follows from either choice, and the page on settings says what to put under `with:`.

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
verified:
  - by: openwiki/0.11.0
    at: 2026-12-22T13:36:11.390Z
sources:
  - id: openwiki-source-65dec6a1179b563fe4ec5c30
    resource: repo://.github/workflows/branch-cleanup.yml
  - id: openwiki-source-000f8c9ad39ddee7fb4eaadc
    resource: repo://actions/branch-cleanup/action.yml
  - id: openwiki-source-938a601885d5545373e6223c
    resource: repo://actions/main-guard/action.yml
  - id: openwiki-source-4a919151846b1135b32aa91a
    resource: repo://actions/merge/action.yml
  - id: openwiki-source-8cb50fa1b2bbd96c772c8bb3
    resource: repo://actions/release/action.yml
  - id: openwiki-source-2081d37e23be8fa56413966e
    resource: repo://actions/review/action.yml
generated: { by: "coding-agent", at: "2026-12-22T13:36:11.390Z" }
---

# Use an action

An action here is one step of a job. The workflow around it is yours: it says when the job runs, what it may do and what is checked out first. This page gives those three for each action.

## A full example

This workflow deletes branches that are done with. It is what this repository uses for itself, with a daily run and `dry-run` added and the action named from outside:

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
      - uses: actions/checkout@v5
        with:
          ref: ${{ github.event.repository.default_branch }}
          fetch-depth: 0
      - uses: AlgoDevelopment/agent-infrastructure-operations/actions/branch-cleanup@main
        with:
          dry-run: "true"
```

With `dry-run` the log lists every branch and what would happen to it, and nothing is deleted. When the list is right, take that line out together with the `with:` above it, because GitHub refuses an empty `with:`.

## What each action needs

| Action | Runs on | Permissions of the job | Checkout before it |
| --- | --- | --- | --- |
| `release`, to check | a pull request | `contents: read` | the whole history (`fetch-depth: 0`) |
| `release`, to release | a push to the main branch | `contents: write` | the whole history |
| `branch-cleanup` | a closed pull request, a timer, by hand | `contents: write`, `issues: read`, `pull-requests: read` | the default branch with the whole history |
| `main-guard` | a push to the main branch | `contents: read`, `pull-requests: read`, `issues: write` | none |
| `review` | a pull request that is opened, reopened or marked ready, or gets a new commit | `contents: read`, `issues: read`, `pull-requests: write` | the trial merge that GitHub makes: `fetch-depth: 2`, and no `ref` |
| `merge` | after `review`, in the same workflow | `contents: write`, `pull-requests: write`, `issues: write`, and `actions`, `checks` and `statuses` to read | none |

`release` decides from the event whether it checks or releases, so the same step stands in both jobs. Three actions need one thing more: `review` a key for Claude, `merge` the names of the six checks, and `release` a settings file. [Settings that decide](settings.md) describes them.

The common repository has a complete example of each workflow in its folder `examples/`. **Take the example at the commit that is in use here, not the one on its main branch.** You get it in `common/examples/` after `git submodule update --init`, and on GitHub when you open the folder `common` of this repository. The main branch there can be newer than the actions here. An action drops a setting that it does not know, and GitHub only warns about it, so a step can do something else than the example says. In your copy, put the action from here in place of the common one, and compare each setting with the `action.yml` here.

## Three rules for all of them

- **The token comes by itself.** Each action takes the job's own token unless you give another one. So if GitHub refuses something, look first at the permissions of the job.
- **Give a job only what it needs.** Set `contents: read` for the whole workflow and more for the one job, as in the example.
- **Never use `pull_request_target`.** It can run the commands of a stranger's change with your token.

## Which version you get

`@main` takes whatever this repository has on its main branch when the job starts. To choose for yourself, name a full commit of this repository instead. That fixes the tool as well, because each action names its commit. [How a new version reaches its users](new-version.md) says what follows from either choice, and the page on settings says what to put under `with:`.

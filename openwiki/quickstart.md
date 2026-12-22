---
id: quickstart
type: guide
title: Quickstart
description: What this repository holds, how its actions reach the tools behind them, and which page answers which question.
tags: [start]
links:
  - rel: references
    to: use-an-action
  - rel: references
    to: settings
  - rel: references
    to: new-version
  - rel: references
    to: tests
verified:
  - by: openwiki/0.11.0
    at: 2026-12-22T13:36:11.390Z
sources:
  - id: openwiki-source-4f2678f93d3fd3835f9f2909
    resource: repo://.github/workflows/test.yml
  - id: openwiki-source-ed77bc20b48d193bace3dde6
    resource: repo://.gitmodules
  - id: openwiki-source-000f8c9ad39ddee7fb4eaadc
    resource: repo://actions/branch-cleanup/action.yml
  - id: openwiki-source-c2a53562b7c94be19c6d3426
    resource: repo://tests/test_actions.py
generated: { by: "coding-agent", at: "2026-12-22T13:36:11.390Z" }
---

# Quickstart

This repository is a thin layer. It chooses the shared tools that AlgoDevelopment's repositories use, and fixes the version of all of them in one place. The tools themselves are in the public repository [common-agent-infrastructure-operations](https://github.com/Level5Factory/common-agent-infrastructure-operations), with their guides.

```text
a workflow in some repository
  names   AlgoDevelopment/agent-infrastructure-operations/actions/<name>@main
            names   Level5Factory/common-agent-infrastructure-operations/actions/<name>@<commit>
                      runs the tool
```

An action here has one step. It calls the common action of the same name at a fixed commit, and hands on each setting that it was given. It adds nothing and changes nothing. So a repository names one place only, and all that name `main` get a new version from one change here.

## Which page answers what

| To | Read |
| --- | --- |
| put an action into a workflow | [Use an action](use-an-action.md) |
| know which settings change the outcome, and which defaults surprise | [Settings that decide](settings.md) |
| move to a newer version of the tools, or go back | [How a new version reaches its users](new-version.md) |
| understand a failed check on a pull request here | [Tests, and what a failure means](tests.md) |
| know in detail what a tool does | the guide that the [README](../README.md) names beside each action. It can be newer than the version in use here |

## The parts

| Place | What it is |
| --- | --- |
| `actions/` | one folder for each action, with one file that says its settings and names the common action |
| `common/` | the common repository as a submodule, for reading it and for running a tool by hand |
| `.github/workflows/` | the tests of this repository, and its own use of the branch clean-up |
| `tests/` | the check that each action has the settings of the common one and hands them all on |

The commit of the common repository stands in several places: once as the submodule, and once in each action. GitHub Actions does not download submodules, so an action cannot reach the tool through `common/` and must name the commit itself. The tool `pins.py` in `common/` moves all of these places together, and a check on each pull request fails if they differ.

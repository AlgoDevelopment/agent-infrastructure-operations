---
id: settings
type: reference
title: Settings that decide
description: The settings of the actions and the shared workflows that change the outcome, the defaults that surprise, and where a setting is read from.
tags: [actions, workflows, settings]
links:
  - rel: describes
    to: use-an-action
  - rel: describes
    to: shared-workflows
verified:
  - by: openwiki/0.11.0
    at: 2026-12-23T01:48:37.430Z
sources:
  - id: openwiki-source-21614821e1d14992d55b5378
    resource: repo://.github/workflows/shared-checks.yml
  - id: openwiki-source-2a7dfe1f497747abdec96bf3
    resource: repo://.github/workflows/shared-review-and-merge.yml
  - id: openwiki-source-000f8c9ad39ddee7fb4eaadc
    resource: repo://actions/branch-cleanup/action.yml
  - id: openwiki-source-938a601885d5545373e6223c
    resource: repo://actions/main-guard/action.yml
  - id: openwiki-source-8cb50fa1b2bbd96c772c8bb3
    resource: repo://actions/release/action.yml
  - id: openwiki-source-c2a53562b7c94be19c6d3426
    resource: repo://tests/test_actions.py
generated: { by: "coding-agent", at: "2026-12-22T13:36:11.390Z" }
---

# Settings that decide

Each action has its settings and their defaults in its own `action.yml`. They are the settings of the common action, word for word, and a test keeps them so. This page names those that change what happens. [Use an action](use-an-action.md) shows where they stand in a workflow.

The common guides are on the main branch there, which can be newer than the actions here. **A setting that is not in the `action.yml` here does nothing**, and GitHub only warns about it.

## The shared workflows

A repository that calls them gives two things: `install` for the checks, which names the packages that its own code and tests need, and the secret `ANTHROPIC_API_KEY` for the review. Both may be missing. Without the secret, the review fails.

Everything else is chosen here, and is the same for every repository. [`shared-checks.yml`](../.github/workflows/shared-checks.yml) names the kinds of check and the version of Python. [`shared-review-and-merge.yml`](../.github/workflows/shared-review-and-merge.yml) makes the choices for the review and the merge, and these change the outcome:

| Setting | Here | What follows |
| --- | --- | --- |
| `method` | `rebase` | each commit of the pull request comes to the main branch as a commit of its own |
| `by-hand` | `none` | no file is kept for a person to merge |
| `max-lines` | not set | the number of changed lines keeps nothing open |
| `max-tokens` | not set | a review may read and write 100000 tokens in all, and 32000 of them are kept for the answer. If the change and what goes with it need more than the rest, the workflow does not review it |
| `hold-label` | not set | the label that stops a merge is `hold` |
| `reverts` and `revert-days` | not set | after two changes for the same issue were taken back in 90 days, a person decides about the next one |
| `patience` | not set | each job waits up to 1200 seconds for the checks |
| `trusted` | the common repository and this one | the reviewer is told when a new commit of one of them is on the main branch there, and does not ask for its code |
| `effort` and `careful-effort` | `medium` and `high` | Claude thinks harder about a change to a file that runs checks, pins packages or tells agents how to work |
| `light`, `light-model` and `light-effort` | some files of a wiki, `claude-haiku-5-5` and `high` | a smaller model reviews a change to only these files, and thinks hard about it |
| `generated` | the notes in `openwiki/.claims/` | of long encoded text in these files, the reviewer gets only the length and the start of a checksum |

What is not set has the default of the common action. The [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/review-and-merge.md#settings) lists all of these settings.

An agent that reviews or merges from its session goes by `.github/land.toml` in the repository of the pull request. [Check, review and merge](shared-workflows.md#when-the-workflow-could-not-review-or-merge) says when it does so. Here a test keeps `method`, `checks`, `trusted`, and the files that count as light or as generated the same in both places. It also sees to it that neither keeps a file for a person.

## branch-cleanup

Its rules can come from a file in the repository that is cleaned, `.github/branch-cleanup.toml` unless `config` names another. `settings` takes the same rules as text in the workflow. If both are there, the file changes only what it names, and the text holds for the rest. With neither, the defaults of the tool hold.

Use `dry-run` for the first run in any repository. It works only with the value `true`. With any other value, such as `yes`, the run is a real one and deletes.

## release

It needs a file that lists the parts of the repository and says where the version of each one stands. That is `.github/release-lines.toml`, unless `config` names another. With `dry-run` set to `true` it says what would be released, and releases nothing.

## main-guard

`note` adds a text to the issue that it opens, such as a link to your rules. `patience` is how many seconds GitHub gets to connect a commit to its pull request, 60 unless you set it. A value that is too small brings false alarms.

## All three actions

`token` is the job's own token unless you give another. GitHub starts no other workflow for what is done with the job's own token. So if a workflow of yours must run when `release` has made a release, give `release` a token of a GitHub App.

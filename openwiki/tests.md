---
id: tests
type: guide
title: Tests, and what a failure means
description: What the two jobs of the test workflow check, what each failure means and how to mend it, and what is not tested.
tags: [tests, how-to]
links:
  - rel: relates-to
    to: new-version
verified:
  - by: openwiki/0.11.0
    at: 2026-12-22T13:36:11.390Z
sources:
  - id: openwiki-source-4f2678f93d3fd3835f9f2909
    resource: repo://.github/workflows/test.yml
  - id: openwiki-source-c2a53562b7c94be19c6d3426
    resource: repo://tests/test_actions.py
generated: { by: "coding-agent", at: "2026-12-22T13:36:11.390Z" }
---

# Tests, and what a failure means

There is no code of our own to test here. What can go wrong is that an action differs from the common action it stands for, or that the places which name the common repository's commit differ from each other. The tests look mainly for these two things.

## Run them

```sh
git submodule update --init
python3 common/tools/pins.py check common
python3 -m pytest -q tests
```

They need Python 3.11 or later, pytest and PyYAML. In a new clone the folder `common/` is empty until the first line has run. Without it the second command does not exist, and the comparison of every action fails because a file is missing.

On GitHub the workflow `test` runs on every pull request and on every push to the main branch. It has two jobs.

## The job `test`

| Failure | What it means | What to do |
| --- | --- | --- |
| `... is at X, and common is at Y` | a workflow or an action names another commit than the submodule | run `pins.py set common` with the one that is right, and do not edit the commit by hand |
| `... is not in common` | the common repository has no such action at this commit, or your copy of `common/` does not have that commit yet | run `git submodule update --init`; if it stays, the name is wrong or the action is newer than the commit |
| `test_the_readme_lists_every_action` | the README does not name one of the actions | add its row, with the name written as `` `actions/<name>` `` |
| `test_an_action_hands_every_setting_to_the_common_one[<name>]` | the action differs from the common one | see below |

The last test compares four things, in this order: the step calls the common action of the same name; the settings are the same, with their descriptions and defaults; each setting is handed on under its own name; each result of the common action is handed back. Before that, an action with more than one step fails, since it would do something of its own.

A likely cause is a new commit whose action has another setting or another description. Copy the difference from `common/actions/<name>/action.yml`, as [How a new version reaches its users](new-version.md) describes. Even a change in the wording of a setting's description counts, so whoever reads the settings here reads what the tool does now.

## The job `try`

An action that calls another action is only really tried on GitHub. So this job runs one of them, the branch clean-up, from the change itself and with `dry-run`. It deletes nothing, and its log shows what it would do.

If it fails while the job `test` passes, look for a permission that the tool needs and the job does not give, or for an error of the new version of the tool.

## What is not tested

- The actions `release`, `main-guard`, `review` and `merge` are compared but never run here.
- The description of an action as a whole, and those of its results. A difference in them passes.
- Whether a new version suits the repositories that use it. The common repository tests its tools, and the person who moves the commit reads what changed.

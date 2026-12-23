---
id: tests
type: guide
title: Tests, and what a failure means
description: What the tests and the two jobs of the test workflow check, what each failure means and how to mend it, and what is not tested.
tags: [tests, how-to]
links:
  - rel: relates-to
    to: new-version
  - rel: relates-to
    to: shared-workflows
verified:
  - by: openwiki/0.11.0
    at: 2026-12-23T01:55:11.072Z
sources:
  - id: openwiki-source-cd9ba4e69e55e460553a85cc
    resource: repo://.github/workflows/checks.yml
  - id: openwiki-source-50c251477709076c0303a510
    resource: repo://.github/workflows/daily.yml
  - id: openwiki-source-4f2678f93d3fd3835f9f2909
    resource: repo://.github/workflows/test.yml
  - id: openwiki-source-c2a53562b7c94be19c6d3426
    resource: repo://tests/test_actions.py
generated: { by: "coding-agent", at: "2026-12-22T13:36:11.390Z" }
---

# Tests, and what a failure means

There is no code of our own to test here. Three things can go wrong: an action differs from the common action that it stands for, the places that name the common repository's commit differ from each other, or a workflow gives a stranger the key or the right to merge. The tests look mainly for these.

## Run them

```sh
git submodule update --init
python3 common/tools/pins.py check common
python3 -m pytest -q
```

They need Python 3.11 or later, pytest and PyYAML. In a new clone the folder `common/` is empty until the first line has run. Without it the second command does not exist, and the comparison of every action fails because a file is missing.

On GitHub, two workflows start on every pull request and on a push to the main branch:

- `checks` runs the seven shared checks. The one called `checks / tests` runs pytest. [Check, review and merge](shared-workflows.md) says what the workflow does, and the [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/checks.md) what the other six look at.
- `test` has two jobs for what only this repository needs. They are described below.

The merge waits for both. After a merge by the workflow they do not run on the main branch, because such a merge starts no other workflow. So a third workflow, `daily`, runs both of them there once a day. If one fails, no pull request shows it: look at the runs of `daily` on the page Actions. GitHub disables a workflow with a timer when nothing has happened in a public repository for 60 days. That is why the timer is in a file of its own, and the checks of a pull request go on without it. Enable `daily` again on the same page.

## The check `checks / tests`

| Failure | What it means | What to do |
| --- | --- | --- |
| `test_the_readme_lists_every_action` | the README does not name one of the actions | add its row, with the name written as `` `actions/<name>` `` |
| `test_the_readme_lists_every_shared_workflow` | the README does not name a workflow whose file begins with `shared-` | add its row, with the name of the file in backticks |
| `test_an_action_hands_every_setting_to_the_common_one[<name>]` | the action differs from the common one | see below |
| `test_nobody_from_outside_starts_a_workflow_that_has_rights[<file>]` | the workflow starts on an event that is not allowed here, such as a comment or `pull_request_target` | use only `pull_request`, `push`, `schedule`, `workflow_call` and `workflow_dispatch` |
| `test_a_job_with_a_key_or_with_rights_leaves_forks_alone[<file>-<job>]` | a job that may write or uses a secret does not leave out pull requests from forks, a job calls a workflow of another repository, or neither the job nor its workflow says what it may do | add the condition that the other jobs have under `if`, call a workflow from `.github/workflows/` here, or add the missing `permissions` |
| `test_a_session_merges_by_the_same_rules_as_the_workflow` | `.github/land.toml` and `shared-review-and-merge.yml` say different things | make the same change in both. Only `person` and `by-hand` cannot change: the test wants `[]` and `none` |
| `test_a_timer_does_not_stand_in_a_file_with_checks` | a workflow that starts on every pull request has a timer, or `daily.yml` has none or does not call both `checks.yml` and `test.yml` | put the timer into `daily.yml`, and call the workflow from there |
| `test_every_kind_has_the_job_that_checks_it` | the names under `CHECKS` in `shared-review-and-merge.yml` are not those of the jobs that run | name `checks / <kind>` for each of the six kinds in `shared-checks.yml` besides `docs`. If you add a kind, or a second job to `checks.yml`, change the test as well |

The test of an action compares four things, in this order: the step calls the common action of the same name; the settings are the same, with their descriptions and defaults; each setting is handed on under its own name; each result of the common action is handed back. Before that, an action with more than one step fails, since it would do something of its own.

A likely cause is a new commit whose action has another setting or another description. Copy the difference from `common/actions/<name>/action.yml`, as [How a new version reaches its users](new-version.md) describes. Even a change in the wording of a setting's description counts, so whoever reads the settings here reads what the tool does now.

## The job that compares the commits

On GitHub it is called `the actions and the submodule name one commit`. It runs `pins.py check common`.

| Failure | What it means | What to do |
| --- | --- | --- |
| `... is at X, and common is at Y` | a workflow or an action names another commit than the submodule | run `pins.py set common` with the one that is right, and do not edit the commit by hand |
| `... is not in common` | the common repository has no such action at this commit, or your copy of `common/` does not have that commit yet | run `git submodule update --init`; if it stays, the name is wrong or the action is newer than the commit |

## The job `try`

An action that calls another action is only really tried on GitHub. So this job runs one of them, the branch clean-up, from the change itself and with `dry-run`. It deletes nothing, and its log shows what it would do.

If it fails while the other checks pass, look for a permission that the tool needs and the job does not give, or for an error of the new version of the tool. The message `GitHub could not be asked about this repository` means that one request to GitHub failed. Run the failed job once more before you look further.

## What is not tested

- The actions `release` and `main-guard` are compared but never run here.
- The settings that the shared workflows give to the common actions are not compared with those in the `action.yml` of these actions. But a pull request here runs both workflows as they are in it, so it tries them. For a draft or a pull request from a fork, only the checks run.
- The description of an action as a whole, and those of its results. A difference in them passes.
- Whether a new version suits the repositories that use it. The common repository tests its tools, and whoever moves the commit reads what changed.

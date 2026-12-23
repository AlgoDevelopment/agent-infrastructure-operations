---
id: new-version
type: process
title: How a new version reaches its users
description: How this repository moves to a newer commit of the common tools, when other repositories notice, and how to go back.
tags: [versions, how-to]
links:
  - rel: depends-on
    to: tests
  - rel: relates-to
    to: use-an-action
  - rel: relates-to
    to: shared-workflows
verified:
  - by: openwiki/0.11.0
    at: 2026-12-23T01:48:37.430Z
sources:
  - id: openwiki-source-21614821e1d14992d55b5378
    resource: repo://.github/workflows/shared-checks.yml
  - id: openwiki-source-2a7dfe1f497747abdec96bf3
    resource: repo://.github/workflows/shared-review-and-merge.yml
  - id: openwiki-source-4f2678f93d3fd3835f9f2909
    resource: repo://.github/workflows/test.yml
  - id: openwiki-source-8cb50fa1b2bbd96c772c8bb3
    resource: repo://actions/release/action.yml
  - id: openwiki-source-c2a53562b7c94be19c6d3426
    resource: repo://tests/test_actions.py
generated: { by: "coding-agent", at: "2026-12-22T13:36:11.390Z" }
---

# How a new version reaches its users

There are no releases and no version numbers here. The version of every tool is one commit of the common repository. A pull request moves it, and its merge is the moment when those who name `@main` get it.

```text
a change is merged in the common repository          nothing happens here yet
a pull request here moves the commit                 the checks run, and Claude reviews the change
it merges once the review approves it                main names the new commit
the next job in a repository that names @main        runs the new version
```

## Move to a newer version

1. **Read what changed:**

   ```sh
   git submodule update --init
   git -C common fetch origin main
   git -C common diff HEAD FETCH_HEAD -- . ':!tests'
   ```

   Look at the actions that are used here, the code that they load from other folders, their settings and their guides. The shared workflows use three more: `check`, `review` and `merge`. A change of a default counts as much as a change of code.
2. **Move all places together:**

   ```sh
   python3 common/tools/pins.py set common main
   ```

   The command takes the newest commit of the common repository's main branch. It moves the submodule and writes the commit into every workflow and action that names the common repository. It commits nothing, so look at the difference first, with `git diff HEAD`: the submodule is staged already. In place of `main` you can give the full name of a commit. Take one that is on that main branch: of any other commit the reviewer sees only the number, and refuses it.
3. **Bring the settings level.** If a setting of a common action is new, gone or changed, or a result is new or gone, the test names the action. Copy the change into the `action.yml` here: a setting under `inputs` and `with`, a result under `outputs`. For a result, the step also needs an `id`, which its value names. [Tests, and what a failure means](tests.md) says how to read the failure. No test holds the settings that the shared workflows give to `check`, `review` and `merge` against these actions, or `.github/land.toml` against its tool. Compare the first with the `action.yml` of each in `common/actions/` yourself, and the second with `common/docs/land.md`.
4. **Open a pull request.** It is [checked, reviewed and merged](shared-workflows.md) like any other, though it changes the shared workflows, which name the commit too.
5. **Bring the wiki level** after the merge, on a new branch. These pages describe settings and defaults, so a change of one makes them untrue. The [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/documentation.md) says how to update them.

Do not change the commit in one file by hand. The next check would refuse it.

## Who gets it, and when

| A repository names | It gets the new version |
| --- | --- |
| `@main` | with the next job that starts after the merge, and for a shared workflow with the next run. It needs no change of its own |
| a full commit of this repository | only when it names a newer commit |

A mistake reaches every repository that names `@main` with its next job, and so does the correction. No person is asked before the merge. If a person should look at a change first, give its pull request the label [`hold`](shared-workflows.md#what-stops-a-merge): it does not merge until the label is gone. A job that is running at the moment of the merge keeps the version that it started with.

A repository that wants to decide for itself names a commit. That is enough: the action or the shared workflow at that commit names the commit of the common tool as well. [Use an action](use-an-action.md) shows where the name stands.

## Go back

Revert the pull request, or run the same command with the earlier commit:

```sh
python3 common/tools/pins.py set common <earlier commit>
```

The command moves only the commit. If the settings changed in between, bring them level again as in step 3. Both ways end in a pull request here, which merges in the same way as the one that moved the commit forward. After the merge those who name `@main` have the earlier version with their next job.

## Add or remove an action

Add `actions/<name>/action.yml` in the form of the others, and a row in the table of the [README](../README.md). The tests find a new folder by themselves. Before you remove an action or a shared workflow, make sure that no repository names it with `@main`: a workflow that names something that is gone fails at its start.

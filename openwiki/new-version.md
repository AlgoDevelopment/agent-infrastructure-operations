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
verified:
  - by: openwiki/0.11.0
    at: 2026-12-22T13:36:11.390Z
sources:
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
a pull request here moves the commit                 the tests compare each action with the common one
a person merges it                                   main names the new commit
the next job in a repository that names @main        runs the new version
```

## Move to a newer version

1. **Read what changed:**

   ```sh
   git submodule update --init
   git -C common fetch origin main
   git -C common diff HEAD FETCH_HEAD -- actions docs examples
   ```

   Look at the actions that are used here, their settings and their guides. A change of a default counts as much as a change of code.
2. **Move all places together:**

   ```sh
   python3 common/tools/pins.py set common main
   ```

   It takes the newest commit of the common repository's main branch. In place of `main` you can give the full name of a commit. It moves the submodule and writes the commit into every workflow and action that names the common repository. It commits nothing, so look at the difference first.
3. **Bring the settings level.** If a setting of a common action is new, gone or changed, or a result is new or gone, the test names the action. Copy the change into the `action.yml` here: a setting under `inputs` and `with`, a result under `outputs`. [Tests, and what a failure means](tests.md) says how to read the failure.
4. **Bring the wiki level.** These pages describe settings and defaults, so a change of one makes them untrue. The [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/documentation.md) says how to update them.
5. **Open a pull request.** A person merges it.

Do not change the commit in one file by hand. The next check would refuse it.

## Who gets it, and when

| A repository names | It gets the new version |
| --- | --- |
| `@main` | with the next job that starts after the merge, without a change of its own |
| a full commit of this repository | only when it names a newer commit |

A mistake reaches every repository that names `@main` with its next job, and so does the correction. That is why a person merges such a change, after reading what is new. A job that is running at the moment of the merge keeps the version that it started with.

A repository that wants to decide for itself names a commit. That is enough: the action at that commit names the commit of the common tool as well. [Use an action](use-an-action.md) shows where the name stands.

## Go back

Revert the pull request, or run the same command with the earlier commit:

```sh
python3 common/tools/pins.py set common <earlier commit>
```

The command moves only the commit. If the settings changed in between, bring them level again as in step 3. Both ways end in a pull request here, and after its merge those who name `@main` have the earlier version with their next job.

## Add or remove an action

Add `actions/<name>/action.yml` in the form of the others, and a row in the table of the [README](../README.md). The tests find a new folder by themselves. Before you remove an action, make sure that no workflow names it with `@main`: a job that names an action that is gone fails at its start.

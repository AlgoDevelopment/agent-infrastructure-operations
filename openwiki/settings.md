---
id: settings
type: reference
title: Settings that decide
description: The settings of the actions that change the outcome, the defaults that surprise, and where a setting is read from.
tags: [actions, settings]
links:
  - rel: describes
    to: use-an-action
verified:
  - by: openwiki/0.11.0
    at: 2026-12-22T13:36:11.390Z
sources:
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

# Settings that decide

Each action has its settings and their defaults in its own `action.yml`. They are the settings of the common action, word for word, and a test keeps them so. This page names those that change what happens. [Use an action](use-an-action.md) shows where they stand in a workflow.

The common guides that this page links to are on the main branch there, which can be newer than the actions here. **A setting that is not in the `action.yml` here does nothing**, a limit too, and GitHub only warns about it.

## merge

This is the action with the most conditions. The [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/review-and-merge.md) lists them. These depend on a setting:

| Condition | Setting | Unless you set it |
| --- | --- | --- |
| All six kinds of check are named, and each has passed: `build`, `types`, `tests`, `lint`, `secrets`, `security` | `checks` | none is named, so nothing merges |
| The change is small enough, added and deleted lines together | `max-lines` | 300 lines |
| It touches no file that is for a person to merge | `by-hand` adds files to the common list | the common list only |
| It does not have the label that holds it back | `hold-label` | `hold` |
| Every other check on the commit ends in time, and none fails | `patience`, in seconds | 1200 |

Two defaults are easy to miss. Without `checks` the action merges nothing, and its job is still green: the reason is in the log. And the merge makes one commit of the whole pull request, because `method` is `squash` unless you say `rebase` or `merge`.

`checks` takes one line for each kind, with the name of the job as GitHub shows it. One job may stand for several kinds. The jobs of the workflow that holds `merge` itself do not count, so name jobs of other workflows:

```yaml
with:
  method: rebase
  checks: |
    build: test
    types: test
    tests: test
    lint: lint
    secrets: scan
    security: scan
```

The action does not look at the result of `review`. Your workflow must do that: let the job with `merge` run only if the result is `approve`.

## review

It needs one of two keys: `claude-code-oauth-token` for a Claude subscription, or `anthropic-api-key` for the Claude API. If both are there, the first is used. Without either, nothing is reviewed and the result is `none`.

The result is the output `verdict`: `approve`, `changes` or `none`. Test for `approve`, never for "not `changes`", or a repository without a key would merge unread.

`spec` names the files that say what the software must do. Without it, the reviewer judges the change by its title and description, the issues that it closes and the repository's rules.

## branch-cleanup

Its rules can come from a file in the repository that is cleaned, `.github/branch-cleanup.toml` unless `config` names another. `settings` takes the same rules as text in the workflow. If both are there, the file changes only what it names, and the text holds for the rest. With neither, the defaults of the tool hold.

Use `dry-run` for the first run in any repository. It works only with the value `true`. With any other value, such as `yes`, the run is a real one and deletes.

## release

It needs a file that lists the parts of the repository and says where the version of each one stands. That is `.github/release-lines.toml`, unless `config` names another. With `dry-run` set to `true` it says what would be released, and releases nothing.

## main-guard

`note` adds a text to the issue that it opens, such as a link to your rules. `patience` is how many seconds GitHub gets to connect a commit to its pull request, 60 unless you set it. A value that is too small brings false alarms.

## All of them

`token` is the job's own token unless you give another. One case needs another: a merge made with the job's token starts no other workflow, because GitHub does not let it. If a release must run after the merge, start it in a different way or give `merge` a token of a GitHub App.

---
id: shared-workflows
type: guide
title: Check, review and merge
description: How a repository takes part in the two shared workflows, what they do with a pull request, what stops a merge, and what an agent does when the workflow could not review or merge.
tags: [workflows, how-to]
links:
  - rel: relates-to
    to: settings
  - rel: relates-to
    to: tests
verified:
  - by: openwiki/0.11.0
    at: 2026-12-23T01:55:11.072Z
sources:
  - id: openwiki-source-0aeddce65581d6a58022a434
    resource: repo://.github/land.toml
  - id: openwiki-source-cd9ba4e69e55e460553a85cc
    resource: repo://.github/workflows/checks.yml
  - id: openwiki-source-50c251477709076c0303a510
    resource: repo://.github/workflows/daily.yml
  - id: openwiki-source-4da3293eda4b985c138127a5
    resource: repo://.github/workflows/review-and-merge.yml
  - id: openwiki-source-21614821e1d14992d55b5378
    resource: repo://.github/workflows/shared-checks.yml
  - id: openwiki-source-2a7dfe1f497747abdec96bf3
    resource: repo://.github/workflows/shared-review-and-merge.yml
---

# Check, review and merge

Two workflows in this repository take a pull request from its first check to its merge. Other repositories call them, and this repository calls them for its own pull requests.

| Workflow | What it does |
| --- | --- |
| `shared-checks.yml` | Runs seven checks, each as a job of its own: `build`, `types`, `tests`, `lint`, `secrets`, `security` and `docs`. The [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/checks.md) says what each one looks at |
| `shared-review-and-merge.yml` | Waits for the checks, has Claude review the change, and merges it if the review approves. The [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/review-and-merge.md) says what the reviewer sees |

They are for public repositories, where GitHub's runners cost nothing. In a private repository the review and the merge are skipped, and an agent can do both [from its session](#when-the-workflow-could-not-review-or-merge).

## Take part

This works in the repositories of AlgoDevelopment. Elsewhere the check `security` refuses the ending `@main`, because it lets a workflow name only repositories of its own owner by a branch.

1. Copy three files from here to the same places in your repository: [`checks.yml`](../.github/workflows/checks.yml), [`review-and-merge.yml`](../.github/workflows/review-and-merge.yml) and [`land.toml`](../.github/land.toml). The comments in the last one speak of this repository, so shorten them.
2. In the two workflows, name the shared workflow from outside. In `checks.yml` that is:

   ```yaml
   jobs:
     checks:
       uses: AlgoDevelopment/agent-infrastructure-operations/.github/workflows/shared-checks.yml@main
   ```

   In `review-and-merge.yml` it is the same line with `shared-review-and-merge.yml`.
3. Under `install` in `checks.yml`, name the packages that your own code and tests need. If they need none, take out `install` together with the `with:` above it.
4. Add the secret `ANTHROPIC_API_KEY` for GitHub Actions. It is a key for the Claude API, and pays for the reviews.
5. Allow merging by rebase in the settings of your repository. The workflow merges only in this way, and without this GitHub refuses it.
6. To have the main branch checked once a day as well, copy [`daily.yml`](../.github/workflows/daily.yml). Its line with `./.github/workflows/checks.yml` stays as it is, since it calls your own copy of that file. Take out its job `test`, unless you have a `test.yml` with `workflow_call` under `on`. Then give the job the permissions that yours needs. [After the merge](#after-the-merge) says why the daily run is useful.

Leave the rest of the two files as it is:

- **The job that calls the checks is named `checks`.** The review waits for `checks / build`, `checks / types` and so on. Under another name they never appear. Then the job `review` fails after 20 minutes.
- **The event is `pull_request`.** With any other event the review is skipped.
- **The permissions of the job stay.** If the calling job has fewer than the called ones, GitHub refuses to start them.
- **The checks stay in a file of their own.** Jobs in the same file as the merge do not count as checks.
- **The file is called `review-and-merge.yml`.** The tool `land.py`, which is described below, looks for the workflow under this name.

You can add workflows of your own. The review and the merge each wait up to 20 minutes for every workflow that runs on the same commit. Neither happens if one fails or takes longer. The other settings are the same for every repository: see [Settings that decide](settings.md#the-shared-workflows).

## What happens to a pull request

1. Each push starts the checks, and ends those of the push before it.
2. The job `review`, which GitHub shows as `claude / review`, waits up to 20 minutes until all checks have passed. If one fails, nothing is reviewed.
3. Claude reads the change and posts a review. It either approves the change or asks for changes.
4. After an approval, the job `merge`, shown as `claude / merge`, merges the commit that was reviewed, by rebase. No person has to agree.

A pull request from a fork gets the checks and nothing else: no key, no review and no merge. If its author is new to the repository, even the checks can wait until a person allows them to run. A person reads it, and merges or closes it. The same holds for `land.py`, which refuses a pull request from a fork.

## What stops a merge

Neither the size of a change nor the files that it touches keep it open for a person. These things do stop it:

| What | What to do |
| --- | --- |
| It is a draft | Mark it ready. Until then the review does not start |
| It has the label `hold` | Take the label off, and run the failed job `review` again. The workflow does not notice by itself that the label is gone |
| A check failed. This can be one of the seven, or a workflow of the repository itself | Mend it and push. If the check passes when you repeat it, run the job `review` again |
| The review asks for changes | Mend all findings and push once. If a finding is wrong, say why in the description, and run the job `review` again |
| A person asked for changes in a review on GitHub | Mend them. Once that person has approved, or the review was dismissed, run the job `review` again |
| It conflicts with the main branch | Rebase it and push |
| It now goes into another branch than the one it was reviewed for | Push a commit, so that everything runs again |
| Changes for the same issue were taken back at least twice in the last 90 days | It is reviewed, but a person decides. If the pull request names no issue, every change that was taken back counts. Each commit that was taken back counts as one |

If one of these things comes up only after the approval, the job `merge` leaves the pull request open. The job is green all the same, and its log says `Left open` and why. Then run `merge` again where the table says `review`.

The last row always ends in this way. Then an agent runs `land.py finish`, as below, and the tool shows the reason together with a code. If a person says yes to exactly this reason, the agent runs the same command again with `--agreed` and the code, and it merges.

## When the workflow could not review or merge

Then the agent that opened the pull request does it from its own session, with `land.py` from the common repository. There are two cases:

| What happened | How you see it | What the agent runs |
| --- | --- | --- |
| There is no review. For example, the key is missing, its credit is used up, or the change is too large for one review | The job `review` failed, and says why. In a private repository it was skipped | `land.py start`, and then `land.py finish` with the answer |
| The review approved, but GitHub refused the merge | The job `merge` is green, and its log says `Not merged` | `land.py finish` |

For pull request 12 of this repository, in a clone of it:

```sh
git submodule update --init
python3 common/tools/land.py start 12                  # writes one file for a reviewer, and prints the task
python3 common/tools/land.py finish 12 <answer file>   # posts the review, and merges if it approves
python3 common/tools/land.py finish 12                 # merges what the workflow has approved
```

The reviewer is a second agent that knows nothing of the work. It gets the task that `start` prints, and nothing else. The [common guide](https://github.com/Level5Factory/common-agent-infrastructure-operations/blob/main/docs/land.md) describes each step. In a repository without the submodule `common/`, clone the common repository to another place and call the tool by its path there. Always run it inside the clone of the repository that the pull request belongs to. It needs Python 3.11 or later, and `gh` signed in as an account that may write to the repository.

`land.py` is no way around a refusal: a failed check and a review that asks for changes stop it too. It reads its settings from `.github/land.toml` on the main branch, so a pull request cannot loosen its own rules. They make the same choices as the workflow, and one more: with `level = true` the branch must hold all of the main branch. If it does not, rebase it and push. Then the checks and the review run again.

## After the merge

A merge by the workflow starts no other workflow, because GitHub does not let it. So a workflow of yours that waits for a push to the main branch, or for a pull request to close, does not run after it. Give such a workflow a timer as well. Only `main-guard` needs none, and would fail on it: it looks for a push that came without a merged pull request. A run by a timer brings no data about a push or a pull request, so its jobs have to work without them: a condition such as `if: github.event.pull_request.merged` would skip the job every time. The checks, the tests and the branch clean-up of this repository run once a day for this reason.

GitHub disables a workflow with a timer when nothing has happened in a public repository for 60 days, and somebody has to enable it again on the page Actions. So keep the timer for your checks in a file of its own that calls them, like `daily.yml` here. Otherwise the checks of a pull request could stop as well, and without them nothing is reviewed or merged. [Use an action](use-an-action.md#what-each-action-needs) says what this means for releases.

## A change to this repository

It goes the same way: checks, review, merge by rebase. This holds for every file, also for the shared workflows, the actions and the rules for agents in [`AGENTS.md`](../AGENTS.md). [Tests, and what a failure means](tests.md) says what is checked.

The two workflows are called here by a path that begins with `./`. GitHub then takes them from the pull request itself. So a change to a shared workflow is tried by its own pull request, before another repository gets it. [How a new version reaches its users](new-version.md) says when the other repositories get it.

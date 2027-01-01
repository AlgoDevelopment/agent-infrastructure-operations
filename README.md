# agent-tool-configs

The tools and settings that this organization's repositories share.

- `common-agent-tools/`: [common-agent-tools](https://github.com/Level5Factory/common-agent-tools), a submodule at a pinned commit. Its actions (release, main guard, branch clean-up and others) are used from here.

A workflow checks out this repository with its submodules, at a pinned commit, and calls an action by its local path:

```yaml
- uses: actions/checkout@v5
  with:
    repository: AlgoDevelopment/agent-tool-configs
    ref: <commit>
    path: .agent-tool-configs
    submodules: true
    persist-credentials: false
- uses: ./.agent-tool-configs/common-agent-tools/actions/release
```

To move to a newer version of the tools, update the submodule here in a pull request, then the pinned commit in each workflow.

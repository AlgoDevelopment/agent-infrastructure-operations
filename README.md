# agent-tool-configs

The tools and settings that this organization's repositories share.

- `common-agent-tools/`: [common-agent-tools](https://github.com/Level5Factory/common-agent-tools), a submodule at a pinned commit. You run its commands and read its guides from here.
- `actions/`: small actions that call those of common-agent-tools at the submodule's commit: `release`, `main-guard` and `branch-cleanup`. A repository calls them by commit:

```yaml
- uses: AlgoDevelopment/agent-tool-configs/actions/release@<commit>
```

GitHub downloads an action without its submodules, so each action here names common-agent-tools and the commit itself. `common-agent-tools/tools/pins.py` keeps those commits equal to the submodule's, and the workflow `pins` checks it on every pull request.

To move to a newer version of the tools:

```sh
python3 common-agent-tools/tools/pins.py set common-agent-tools main
```

Then open a pull request here, and after it merges, move the commit that each repository names.

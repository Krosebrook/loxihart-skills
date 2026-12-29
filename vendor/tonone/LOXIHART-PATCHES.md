# Loxihart patches to this vendored tonone snapshot

This directory is a snapshot of [tonone-ai/tonone](https://github.com/tonone-ai/tonone) recorded in `.source.json`. The upstream [LICENSE](LICENSE) is unchanged.

Items 1–5 describe the original catalog and manifest work. The v1.17.2 snapshot includes upstream `team/` trees.

1. **Local `source` paths for present bundles.** Four marketplace entries pointed at GitHub tree URLs (`https://github.com/tonone-ai/tonone/tree/main/bundle/...`) even though those directories exist in this snapshot. Their `source` values were rewritten to `./bundle/<name>`:
   - `design-team`
   - `data-science-team`
   - `secops-team`
   - `devx-team`
2. **Catalog trimmed to paths that exist here.** 307 marketplace entries whose `source` paths are not in this snapshot were removed: 160 GitHub tree URLs under `team/...`, 146 local `./team/...` entries, and `./skills/contribute`. Files that are present were not deleted.
3. **Entry versions synced to `plugin.json`.** All 150 remaining marketplace entries declared stale versions (mostly `0.6.6`; also `1.0.0`, `0.6.1`, `0.8.0`, and `1.2.0`–`1.8.0`). Each was updated to match its `plugin.json`, which is `1.9.1` in this snapshot.
4. **Unknown `type` field removed.** `claude plugin validate --strict` treats warnings as errors. The validator warned on an unknown top-level `type` field (`"skill"`) in 139 remaining marketplace entries and 140 nested `plugin.json` manifests (including `skills/form-brief`, which has a manifest but no catalog entry). The field is ignored at load time, so it was removed. Hook `"type": "command"` values in the root plugin were left untouched.
5. **Plugin-root `CLAUDE.md` relocated.** Newer upstream snapshots ship a `CLAUDE.md` at the plugin root. `claude plugin validate --strict` warns that this file is not loaded as project context and treats that warning as an error. The script moves it to `docs/CLAUDE.md` (or `docs/CLAUDE.upstream.md` if that name is already taken). This snapshot did not include a root `CLAUDE.md`.
6. **Legacy team hook metadata archived.** The 31 known legacy array-form hook files from v1.17.2 are kept byte-for-byte as `hooks/post-install.upstream.json`. These files contain `post_install` commands; Atlas also has an Agent `PostToolUse` prompt in the same array. Claude Code requires an event-keyed object and does not support a `post_install` hook event. The archive path is not auto-loaded, so setup remains manual and the Atlas prompt stays inactive.

7. **Prebuilt hook programs dropped.** From v1.23.0, upstream ships four stripped native programs in `bin/` (`tonone-hook-darwin-arm64`, `tonone-hook-darwin-x64`, `tonone-hook-linux-arm64`, `tonone-hook-linux-x64`) plus `SHA256SUMS` and `STAMP`. `hooks/launch.sh` runs them for most hooks, including the guard before shell commands and file edits. Their checksums match each other, but nothing here shows they were built from the Rust source in `rust/`, so the script removes them and leaves any other file in `bin/`. It also removes `scripts/install-rust-bins.sh`, the upstream release script that copies those programs into `bin/`, so nothing in this snapshot can put them back. With no program in `bin/`, `launch.sh` runs each hook's JS version, which is readable in this snapshot.

These patches are applied by `.github/scripts/patch_tonone.py`. Run the patcher before validating a fresh upstream copy.

## Re-sync from upstream

From the repository root, one command fetches a new snapshot, keeps this file and the upstream LICENSE, reapplies the patches above, and runs `claude plugin validate --strict vendor/tonone` when the CLI is available:

```bash
python3 .github/scripts/patch_tonone.py sync
```

That uses the latest GitHub release of `tonone-ai/tonone`. Pin a tag, branch, or commit with `--ref`:

```bash
python3 .github/scripts/patch_tonone.py sync --ref v1.17.2
```

A weekly (and manual) workflow, `.github/workflows/sync-tonone.yml`, runs the same sync and opens a pull request when the snapshot changes. It does not merge automatically. If a patch or strict validation fails on the new snapshot, it still opens the pull request, as a draft with a note, and the run goes red. Because pull requests opened by the workflow token do not trigger other workflows, it dispatches `validate` on the sync branch itself.

The script is idempotent: `apply` on an already-patched tree writes nothing.

## Maintenance rules

1. **Never edit `vendor/tonone` by hand.** Every change comes from a sync or from a numbered patch in `.github/scripts/patch_tonone.py`. CI enforces this with `python3 .github/scripts/patch_tonone.py verify`, which rebuilds the snapshot from the upstream commit pinned in `.source.json`, applies the patches, and fails on any file that differs. `--check` only proves the patches are applied; `verify` also catches hand edits and stray files. This file and `.source.json` are the only exceptions.
2. **A new patch needs three things in the same pull request:** the code in `patch_tonone.py` (idempotent, and listed in its docstring), a regression test in `.github/scripts/test_patch_tonone.py`, and a numbered entry above.
3. **Upstream changes come in only through sync pull requests.** When one fails, fix it in that pull request with a new patch, not by editing the snapshot.
4. **The Claude Code CLI is pinned** in `.github/claude-code-version` and installed by `.github/scripts/install_claude_cli.sh` in both `validate` and `sync-tonone`, so a new CLI release cannot change CI on its own. The weekly `cli-canary` workflow runs the same strict validation against the latest release, an hour before the sync. When it is green on a newer version, bump the pin in a pull request. When it is red, fix the rule it reports first.

When CI fails on the vendored tree, reproduce it locally:

```bash
python3 -m unittest discover -s .github/scripts -p test_patch_tonone.py
python3 .github/scripts/patch_tonone.py --check
python3 .github/scripts/patch_tonone.py verify
bash .github/scripts/validate_plugins.sh
```

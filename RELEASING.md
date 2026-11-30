# Releasing

How a version of xv-agents is cut, and how a patch reaches a release line while the next version is built on `main`.

## Versions

- Versions are `0.MINOR.PATCH`, tagged `v0.MINOR.PATCH`.
- A minor version (`v0.7.0`) is a new way of working, or a change that makes people change how they use XV: a renamed or removed flag, a new required setting.
- A patch version (`v0.6.9`) is fixes and small additions that need nothing from people beyond optional config.
- `main` holds the next version's work as it lands. It is not a release.
- Each minor version has a release branch, `release/0.MINOR`, cut from its first tag. Patches to that line land there and are tagged there.
- The README installs from a tag, so people get a release, and a patch, but not unreleased work.

## Cut a release from `main`

1. Run the suite: `python3 tests/run.py` (it uses every core).
2. In one commit, with the subject `v0.MINOR.PATCH`:
   - `VERSION`: the new version.
   - `CHANGELOG.md`: rename `## Unreleased` to `## 0.MINOR.PATCH, <date>`.
   - `README.md`: the tag in the `git clone --branch` line, and the tag the CI examples pin.
   - `ci/github/xv-inspector.yml`, `ci/github/xv-listener.yml`, `ci/github/xv-wall.yml`: the `ref:` of the xv-agents checkout.
   - `grep -rn 'v0\.MINOR\.OLD' README.md ci/` finds each old pin.
3. Push `main`, tag the commit, and push the tag: `git tag v0.MINOR.PATCH && git push origin v0.MINOR.PATCH`.
4. For a new minor version, cut its release branch from the tag: `git push origin v0.MINOR.0:refs/heads/release/0.MINOR`.
5. Write the release notes and create the release (below).

## Patch a release line

While the next minor version is open on `main`, a fix that cannot wait goes on the release branch.

1. Open the slice on the release branch: `xv slice new <id> ... --base origin/release/0.MINOR`. The watch runs the `xv` from your clone, which may be newer than the line it patches; that is accepted, as for a slice that changes XV.
2. Run the slice as usual. Open its PR against the release branch: `gh pr create --base release/0.MINOR`.
   The release branch's `CHANGELOG.md` starts at its last version, with no `## Unreleased`; the PR adds that heading above it, with the change's bullet.
   A docs-only change needs no slice; open the PR from a branch made from the release branch.
3. Squash-merge it. `Closes #N` closes an issue only on a merge into the default branch, so close each issue by hand with a comment that names the PR and the tag.
4. On the release branch, cut the patch as in "Cut a release from `main`", steps 1 to 3, with the patch version, and push the release branch instead of `main`.
5. Create the release with `--latest=false` when a newer minor version is already out (below).
6. Carry the fix to `main`:
   - `git cherry-pick <the squash commit>` onto `main`. Resolve what the next version changed. A change that was written on `main` first is already there; skip this.
   - In `main`'s `CHANGELOG.md`, add the `## 0.MINOR.PATCH, <date>` section below `## Unreleased`, as it reads on the release branch.
   - While the patched line is still the newest release, bump `VERSION`, the README's install tag and the CI pins on `main` too, so the default branch tells people to install the patch.
   - Run the suite and push.

## Release notes

Write them in a file and pass it with `--notes-file`. The shape:

- One line: what this version is for.
- `## What changed`: one bold lead per change, then a sentence or two, with its issue numbers.
- `## Upgrading`: what each kind of install does (skills, config, estimation guide, CI examples). Say "nothing to change" where nothing does.
- A link to `CHANGELOG.md` at the tag.
- The last line is the footer for the assistant that wrote the notes, such as `🤖 Claude on behalf of Sean`.

The title is `v0.MINOR.PATCH: <what this version is for, in a few words>`.

```sh
gh release create v0.MINOR.PATCH --title "v0.MINOR.PATCH: ..." --notes-file notes.md
gh release create v0.6.9 --title "v0.6.9: ..." --notes-file notes.md --latest=false   # a patch to an older line
```

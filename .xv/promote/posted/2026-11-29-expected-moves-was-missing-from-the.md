---
action: sighting
shared_repo: seanpk/xv-agents
issue: 229
entry_file: learnings.md
entry: "2026-11-27: `expected_moves` was missing from the packet's front matter"
status: posted
drafted: 2026-11-29
approved_by: Sean Kennedy
posted: 2026-11-29
ref: "seanpk/xv-agents#229"
url: "https://github.com/seanpk/xv-agents/issues/229#issuecomment-7262819721"
---

### Sighting: seanpk/xv-agents · 2026-11-29 · id 897bc02a
Skills that make the Xtreme Vibing agents real

- Rule here: the packet's `expected_moves` is the number of `moved_tests` entries marked expected in the slice record -> the packet writer fills it from the record (or the check reads the record alone), instead of the inspector typing it
- Kind: brief
- Applies to: any
- Example: Two stops on `expected_moves_wrong` in this repo, each answered by a person for a count the record already held. On 2026-11-19-wall-keep the inspector wrote 1 where the record held 0: it counted a slice-only removal as an expected move. On 2026-11-25-failed-step the slice had no moved tests, and the inspector left the field out of the packet's front matter. In both, the rest of the packet was right.
- Local entry: `.xv/learnings.md`: 2026-11-27: `expected_moves` was missing from the packet's front matter

🤖 Claude on behalf of Sean

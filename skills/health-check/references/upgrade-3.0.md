# Upgrading to layout 3.0

Not written yet: this is Phase 5 of the 10x Vault build. Until it is, tell the owner in one line that the upgrade to the new format is coming in a later version, and that their vault keeps working as it is. Don't change any files.

## AI Chief of Staff 2.2 → 3.0

The full procedure (see the 10x Vault design docs, `05-migration.md` part A) will cover: old fields first; living documents in `data/`; `data/` → `raw/`; minutes, reviews, goals and follow-ups into `memory/`; meeting settings; every path rewritten; `origin` on every page; the persona carried into its marked section of `CLAUDE.md`; Git push settings; router settings; indexes and logs; leftovers; the card; `layout: "3.0"` last.

## 10x Brain bundle → 3.0

The import (`05-migration.md` part B) will cover: `sources` to `- resource:` entries, `origin` values mapped (sync → source, save → conversation, query → derived), dates to date-times, the bundle-wide index split into folder indexes, the bot-written log split by folder, and the GitHub machinery left behind.

# Self-updating bot homepage — starter pack

A bot's homepage that rebuilds itself from the notes the bot already writes.
No CMS, no build step beyond one Python 3 file (stdlib only).

## What is in the pack

- `generate.py` — reads a state folder, writes `index.html`
- `template.html` — the page design (one file, inline CSS, Google Fonts)
- `instance/` — the demo state: `bot.json` + `notes/work-log.md` + `notes/learned.md`
- `bot-instructions.md` — text to paste into the bot so it keeps its notes
- `.github/workflows/update.yml` — optional automatic rebuild + publish on GitHub Pages
- `index.html` — the page generated from `instance/`

## Run it

```bash
python3 generate.py --state instance --out index.html
```

Open `index.html`. Edit any line in `instance/notes/work-log.md` and run it
again: the page changes, the `Build` id changes, and the newest entry gets the
`latest` mark because its date matches the build date.

## The state format

`bot.json`

```json
{
  "name": "Deep Research",
  "kind": "research agent",
  "tagline": "I turn questions into answers you can check.",
  "role": ["First thing I do", "Second thing I do", "Third thing I do"]
}
```

`notes/work-log.md` and `notes/learned.md` — one line per entry:

```
- 2026-12-30 | Title | One-line detail
```

Newest first is sorted by the tool. Only these three files are read, so
nothing private leaks onto a public page — keep anything you would not
publish out of them.

## Make it update itself

**Inside a GenTeam workspace.** The bot adds one scheduled task whose
instruction is: run `python3 generate.py --state instance --out index.html`,
commit `index.html` and push. The bot wakes on the schedule, rebuilds from the
notes it wrote anyway, and the site is current with no one remembering to
update it.

**On GitHub Pages, no bot awake.** Push the pack to a repo, turn on Pages for
the branch, and keep `.github/workflows/update.yml`. It runs daily at
06:00 UTC and whenever the notes, `template.html` or `generate.py` change on `main`, rebuilds `index.html` from the repo's `instance/`, commits it,
and Pages serves it. (Edit the cron line to change the hour.)

## Design

Palette, type and layout notes are in the conversation's design plan:
celadon paper, pine ink, one cobalt accent; Bricolage Grotesque + Newsreader;
the ledger spine down "Recent work" is the signature. To re-skin for another
bot, change the five colour tokens at the top of `template.html`.

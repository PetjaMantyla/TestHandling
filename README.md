# Testikirja

*Suomeksi: [README_FI.md](README_FI.md)*

A phone-friendly checklist for manual tests. Testikirja ("test book") finds
every `TESTIT.md` and `tests.md` file under a projects folder, shows the
tests as a list and writes checkmarks and dated notes **straight back into
the same file**. The results travel with the code in version control; there
is no separate database.

File format: [FORMAT.md](FORMAT.md). Needs only Python (3.10+, standard
library only) or Docker. The user interface is in English and Finnish (see
*Languages*); the note format and the command line are in Finnish.

## Starting

```bash
docker compose up -d --build
```

Open `http://<machine-ip>:8765/` on your phone. By default `~/code` is
searched; another folder can be set in a `.env` file:

```
PROJEKTIT=/path/to/projects
PORTTI=8765
UID=1000
GID=1000
```

Without Docker: `python3 testikirja.py palvele --juuri ~/code`.

## Use

The labels below are those of the English interface.

- **The box** marks a test done or open. *Undo* in the notice reverts the
  change for five seconds.
- **Done when** is shown at the start of a section: what must be seen for
  its tests to pass, with which data, and what may change. *Why* and
  *Method* are shown with it when the section has them.
- **Manual / Automated**: reviews of automated tests (`[AUTO]`) have a tab
  of their own.
- **✎ Propose** writes a proposal to change, improve or remove the test
  under it (`*1.12.2026: Ehdotus (poisto): …*`).
- **ⓘ Background** shows the paragraphs at the start of the
  section: what the test checks and why.
- **＋ Note** adds the line `*25.11.2026: text*` under the test. With *Mark
  done at the same time* the test is ticked in the same step. An unfinished note is kept if the sheet is closed
  by accident.
- **Open / All / Done**, search and the hardware
  tags (`[TI]`, `[SIM]`…) narrow the list. The choice is remembered per file.
- The page reloads the file when it becomes visible and every 30 s, so edits
  made in an editor show up.

Changes are left uncommitted in the project's working tree — commit them as
usual after a test session.

## Checking a file

```bash
python3 testikirja.py tarkista ~/code/project/docs/TESTIT.md
```

Prints the number of tests and warns about structure that could send a
checkmark to the wrong test (two tests with the same name in the same
place), tabs and a wrong date format. It also mentions sections without
*Done when* and proposals not yet handled.

## Languages

The user interface follows the browser's language and falls back to English.
The language can be changed at the bottom of the file list; the choice is
remembered in the browser.

To add a language, copy `static/lang/en.json` to `static/lang/<code>.json`
(e.g. `sv.json`), translate the values and set `_name` to the language's own
name (`Svenska`). Keep the keys and the `{placeholders}` as they are; the
unit tests check that every language file has the same keys as `fi.json`.
Rebuild the container (`docker compose up -d --build`) and the language shows
up in the list. A missing text falls back to Finnish.

The file format (`[x]`, notes `*d.m.yyyy: …*`, `**Valmis, kun:**` /
`**Done when:**`) and the `tarkista` output do not depend on the interface
language.

## Instructions for AI agents

The folder `agents/` has ready instructions for an AI coding agent: how to
write tests in this format, what belongs in the test file and when tests
must be reopened. **They work only when installed into your environment** —
the agent reads them from its own instruction file, not from this
repository.

| Agent | File | Install into |
|---|---|---|
| Claude Code | `agents/CLAUDE.md` (Finnish `CLAUDE_FI.md`) | `~/.claude/CLAUDE.md` (all projects) or a project's `CLAUDE.md` |
| Codex and other agents that read `AGENTS.md` | `agents/AGENTS.md` (Finnish `AGENTS_FI.md`) | e.g. `~/.codex/AGENTS.md` (all projects) or a project's `AGENTS.md` |

For example, for Claude Code in all projects:

```bash
cat ~/code/Testikirja/agents/CLAUDE.md >> ~/.claude/CLAUDE.md
```

The instructions assume Testikirja is checked out in `~/code/Testikirja`;
change the paths if it is elsewhere. After pulling a new version, replace
the old section in your file instead of appending a second one.

## Limitations

- **One person, one working copy.** Testikirja writes into the working tree
  of the machine it runs on and never commits. Results reach the remote
  repository only when someone commits and pushes them, under their own
  name. It does not record who ticked a test or wrote a note, so several
  people testing the same project each need their own copy and must commit
  and push themselves.
- **A tick means "done once".** `[x]` does not tell for which version the
  test passed. Tag the commit when a test round is finished, and reopen the
  critical tests for the next release.
- No login: meant for a local network. Do not open the port to the
  internet — anyone on the network can edit the test files.
- Notes cannot be edited or removed in the user interface; do it in an
  editor.
- A test is identified by its line number and title. If the file is edited
  at the same time and the title changes, the edit is refused and the page
  asks to reload.

## Future work: testing together

Several people on the same project, each with their own GitHub account, with
the results still in the Markdown file in git (no separate database):

1. **One shared Testikirja** on a server everyone reaches over a VPN
   (e.g. Tailscale or WireGuard).
2. **Who did it:** a name or login, recorded in ticks and notes, e.g.
   `*28.11.2026 Name: text*`.
3. **Automatic commit and push** at the end of a test session or every few
   minutes, with the person who ticked as the commit author and one service
   account as the committer.
4. **Branch protection** to match: an exception for the service account, or
   it opens a pull request of its changes.

Test runs per version with their own history and reports would need a test
management tool with a database instead; that is out of scope.

## Development

```bash
python3 -m unittest discover -s tests
```

Every document is in two languages: English (`README.md`, `FORMAT.md`) and
Finnish (`README_FI.md`, `FORMAT_FI.md`). Change both together.

# Testikirja

*Suomeksi: [README_FI.md](README_FI.md)*

A phone-friendly checklist for manual tests. Testikirja ("test book") finds
every `TESTIT.md` and `tests.md` file under a projects folder, shows the
tests as a list and writes checkmarks and dated notes **straight back into
the same file**. The results travel with the code in version control; there
is no separate database.

File format: [FORMAT.md](FORMAT.md). Needs only Python (3.10+, standard
library only) or Docker. The user interface and the note format are in
Finnish.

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

- **The box** marks a test done or open. *Kumoa* (undo) in the notice
  reverts the change for five seconds.
- **ⓘ Tausta** (background) shows the paragraphs at the start of the
  section: what the test checks and why.
- **＋ Huomio** (note) adds the line `*25.11.2026: text*` under the test.
  With *Merkitse samalla tehdyksi* (mark done at the same time) the test is
  ticked in the same step. An unfinished note is kept if the sheet is closed
  by accident.
- **Avoimet / Kaikki / Tehdyt** (open / all / done), search and the hardware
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
place), tabs and a wrong date format.

## Limitations

- No login: meant for a local network. Do not open the port to the
  internet — anyone on the network can edit the test files.
- Notes cannot be edited or removed in the user interface; do it in an
  editor.
- A test is identified by its line number and title. If the file is edited
  at the same time and the title changes, the edit is refused and the page
  asks to reload.

## Development

```bash
python3 -m unittest discover -s tests
```

Every document is in two languages: English (`README.md`, `FORMAT.md`) and
Finnish (`README_FI.md`, `FORMAT_FI.md`). Change both together.

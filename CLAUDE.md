# Testikirja – instructions for Claude

A public repository (`PetjaMantyla/TestHandling`). The owner approves every
change, commit, push and container rebuild separately.

## Documents in two languages

Every document exists in English and in Finnish:

| English (GitHub landing page) | Finnish |
|---|---|
| `README.md` | `README_FI.md` |
| `FORMAT.md` | `FORMAT_FI.md` |
| `agents/CLAUDE.md` | `agents/CLAUDE_FI.md` |
| `agents/AGENTS.md` | `agents/AGENTS_FI.md` |

The files in `agents/` are instructions for agents in *other* projects, to be
installed into the user's environment (README: "Instructions for AI
agents"); they are not instructions for working on this repository.
`CLAUDE.md` and `AGENTS.md` in `agents/` have the same content apart from
their first comment. A change to the test practice goes into all four.

- A new document gets both versions: `NAME.md` in English and `NAME_FI.md`
  in Finnish, each linking to the other on its first lines.
- A change to one is made to the other in the same commit, with the same
  content (not a summary).
- The user interface, the command names (`palvele`, `tarkista`) and the note
  format stay in Finnish; the English documents explain them.

## User interface languages

All text in the user interface comes from `static/lang/<code>.json` through
`t()` (or `tt()` inside functions where `t` is a test), and server errors are
sent as a key (`koodi`) that the interface translates. A new text gets a key
in **every** language file; `fi.json` is the reference and the fallback. The
unit tests check that the keys and `{placeholders}` match and that every key
used in `index.html` exists.

## Before a commit

- `python3 -m unittest discover -s tests` passes.
- No tokens, passwords or names and details of the owner's other projects in
  code, tests, examples or commit messages: use generic examples.
- A change to the file format (`FORMAT.md` / `FORMAT_FI.md`) affects every
  project's test files: tell what it means for existing files.

## Branch `main`

`main` is protected: no force pushes, no deletion, and changes from others
come through a pull request that the owner approves.

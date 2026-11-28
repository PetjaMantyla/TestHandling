<!-- Testikirja: instructions for an AI coding agent (AGENTS.md: Codex and other agents). Install them into your
     environment, not into this repository: see README.md, "Instructions for
     AI agents". Suomeksi: AGENTS_FI.md. -->

## Manual tests (Testikirja)

Every project's manual tests (run on real hardware, a server or a phone) are
in one file, `TESTIT.md` or `tests.md`, inside the project folder, so that
Testikirja (https://github.com/PetjaMantyla/TestHandling, checked out in
`~/code/Testikirja`) finds them. The format is in Testikirja's `FORMAT.md`
(in Finnish `FORMAT_FI.md`); read it before adding tests.

- One test = one `- [ ]` checkbox; title `**[TAG] Name.**`
- Numbered steps, the expected result as an indented checkbox under the step
- A note is an indented italic line under the test: `*25.11.2026: text*`
- Background as ordinary paragraphs at the start of the section (`FORMAT.md`
  rule 9): what the test checks and why, which fault was fixed and in which
  commit, what has already been tried and what a right result looks like.
  Testikirja shows it behind the ⓘ Tausta button, and whoever ticks the test
  must be able to decide the result without remembering the history.
- Every section with open tests has a `**Done when:**` paragraph (`FORMAT.md`
  rule 10; `**Valmis, kun:**` in Finnish files): what must be seen for the
  test to pass and when it fails; with which data (a test copy or
  production) and what may change in production; what is cleaned up. If the
  result already shows in production data, write it as a dated note with the
  evidence.
- `[x]` only when the test was run and the result matched what was expected
- If a project has no test file and something comes up that a build cannot
  show, create the file in this format

**What belongs in the file.** Only tests that need the user: real hardware,
a phone and its camera, program windows on a workstation, another operating
system, the look of something, or maintenance on a real server. Whatever an
automated test, a check script, or you yourself in a browser or by reading
from a server can show, do that instead. Write what you checked yourself as
a dated note, not as an open checkbox.

**Automated tests for review** (`FORMAT.md` rule 11): every automated test file
of the project has its own section in the test file with the paragraphs
**Why:**, **Method:** and **Done when:** (in Finnish files **Miksi:**,
**Menetelmä:**, **Valmis, kun:**) and an `[AUTO] Reviewed` test. A new test
file gets its section in the same change. When the tests change so that the
description no longer holds, update it and reopen the review.

**Proposals** (`FORMAT.md` rule 12): when the user asks you to handle the
proposals in a test file (`*…: Ehdotus (muutos|kehitys|poisto): …*`), carry
them out or explain why not, and write
`*d.m.yyyy: Käsitelty: what was done (commit).*` under each. `tarkista`
lists the ones not yet handled.

**When you add tests,** tell the user in your answer which tests you added
and why a machine cannot check them.

**Critical tests again after a change.** If a code change affects a critical
test the user has already ticked (e.g. safety, motion and motors, saving or
losing data, money and stock, permissions), reopen it: change `[x]` → `[ ]`
and add the note `*d.m.yyyy: reopened because <change> (<commit>).*` under
it. Tell the user which tests you reopened in the same answer. When unsure
whether a change affects a test, reopen it rather than leave the question
open.

Check the format: `python3 ~/code/Testikirja/testikirja.py tarkista <file>`.
The user ticks the tests on a phone with Testikirja, which writes ticks and
notes straight into the file, so do not invent other note formats.

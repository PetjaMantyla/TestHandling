# Test file format

*Suomeksi: [FORMAT_FI.md](FORMAT_FI.md)*

Each project's manual tests are in one Markdown file named `TESTIT.md` or
`tests.md` (case does not matter). Testikirja finds the file anywhere in the
project folder and writes checkmarks and notes straight into it, so the
results travel with the code in version control.

Check a file: `python3 testikirja.py tarkista path/TESTIT.md`

## Rules

1. **One test = one checkbox.** The line starts with `- [ ]` (open) or
   `- [x]` (done). Other lists and paragraphs are background, not tests.
2. **Tick only a test that was run.** `[x]` means the test was run on real
   hardware or a real server and the result matched what was expected. If it
   did not, the box stays empty and the difference is written as a note.
3. **Title in bold** when the description is longer than a line:
   `- [ ] **Name.** The description goes on…`. Without bold, the whole line is
   the title.
4. **Hardware requirement in brackets** at the start of the title when tests
   need different hardware: `- [ ] **[TI] Heartbeat.** …`. The tags are
   explained at the start of the file. Testikirja filters by them.
5. **Grouping with headings** `##` and `###`. `#` is the name of the file.
6. **Numbered steps, the expected result as a checkbox** under the step, when
   a test is an action plus a check. Testikirja shows the step with the test:

   ```markdown
   1. Open **Settings** from the menu on a phone.
      - [ ] Settings fit on the screen without scrolling sideways.
   ```

7. **Continuation lines are indented** to the text of the test line (usually
   6 spaces after `- [ ] `). An empty line ends the test.
8. **A note is an italic, dated line under the test:**

   ```markdown
   - [ ] **[TI] Serial bus over the cable.** The controller shows the link…
         *25.11.2026: link works, 0 CRC errors.*
   ```

   The date is written `d.m.yyyy` (Finnish). A note may go on over several
   lines as long as it ends with `*`. Bold (`**…**`) is allowed inside a note.
   Testikirja adds notes in this form; a similar note written by hand shows
   the same way.

9. **Background at the start of a section.** Ordinary paragraphs under a
   heading (not lists, tables, indented lines or horizontal rules `---`) are
   the section's background. Testikirja shows them behind the **ⓘ Tausta**
   button of every test in the section. Write there what the test checks and
   why: what fault was fixed, in which commit, with which data it has already
   been tried and what is still untried. Whoever ticks the test must be able
   to decide the result without remembering the history.

10. **Done when.** Every section with open tests has a paragraph in its
    background that starts with `**Done when:**` (in Finnish files
    `**Valmis, kun:**`). It tells:
    - exactly what must be seen for the test to pass, and when the result is
      a fail;
    - with which data the test is run (a test copy or production) and what
      may change in production;
    - what is cleaned up after the test.

    Testikirja shows it always visible at the start of the section and in the
    note sheet. `tarkista` lists the sections that lack it. If the result of a
    test already shows in production data, write that as a dated note with
    the evidence (e.g. item numbers and the date).

11. **Review of automated tests.** The project's automated tests are
    described in the same file for review, in a `##` section of their own
    (e.g. `## Automaattiset testit`). Each test file or other set of tests is
    a `###` section with three named paragraphs and one `[AUTO]` test:

    ```markdown
    ### tests/routes/test_fill.py – fill page (6 tests)

    **Why:** which fault the tests prevent and why it matters.

    **Method:** what is tested and how: data, tools and what is left out.

    **Done when:** when the reviewer accepts the tests.

    - [ ] **[AUTO] Reviewed.** The description matches the tests, and they
          check the right things.
    ```

    In Finnish files the paragraphs are **Miksi:**, **Menetelmä:** and
    **Valmis, kun:**. Testikirja shows the `[AUTO]` tests on their own
    *Automated* tab and the named paragraphs at the start of the section. A
    tick means the reviewer has read the description and accepts the tests as
    they are. When the tests change so that the description no longer holds,
    the description is updated and the review reopened. **Why:** and
    **Method:** can be used in sections of manual tests too.

12. **Proposals.** A proposal can be written under any test:
    `*1.12.2026: Ehdotus (muutos): text*` (or `kehitys` = improvement,
    `poisto` = removal; the keywords are Finnish in every file). Testikirja's
    **✎ Propose** button writes it. When the proposal has been handled, the
    note `*2.12.2026: Käsitelty: what was done (commit).*` goes under it.
    `tarkista` lists the proposals not yet handled.

## Example

```markdown
# Project – Tests

| Tag | Needs |
|---|---|
| **[SIM]** | Software only, simulation |
| **[HW]** | Board connected |

## A. Link

**Done when:** the packet counter grows during a 10-minute run and no CRC
errors pile up. Run on a test board; the production unit is not touched.

- [x] **[HW] Packets get through.** The received count in diagnostics grows
      and no CRC errors pile up.
      *25.11.2026: 699 packets, 0 errors.*
- [ ] **[SIM] Timeout.** Force a timeout: the state turns to fault.

## B. Phone view

1. Open the page on a phone.
   - [ ] The menu fits on the screen without scrolling sideways.
```

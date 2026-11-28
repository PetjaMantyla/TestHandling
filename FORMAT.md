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

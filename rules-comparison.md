# Rules Comparison

A decision-by-decision comparison of two `rules.md` files for loading the Goodbooks ISBN data into `books.db`:

- **Jeremy:** [jerinsell/language-of-computation-week3-assignment, `assignment` branch](https://github.com/jerinsell/language-of-computation-week3-assignment/tree/assignment), including the "Answers to Claude's questions" section (Q1–Q18).
- **Colt:** [coltping/language-of-computation-week3-assignment, `assignment` branch](https://github.com/coltping/language-of-computation-week3-assignment/tree/assignment), including section 7, "Answers to Claude's questions".

This file only describes where the two sets of rules agree and differ. It does not judge which is better.

**Verdicts used below:**
- **Agree:** both rules lead to the same outcome.
- **Disagree:** both rules address the decision, with different outcomes. Where they agree on the main outcome but differ in a detail (such as whether a warning is logged), the detail is described.
- **Only Jeremy** / **Only Colt:** only one file says anything about it.

## 1. What counts as a valid ISBN

| # | Decision | Jeremy | Colt | Verdict |
|---|---|---|---|---|
| 1 | What a valid ISBN-10 is | 9 digits + digit or capital X; mod-11 check digit (R1) | Same (§1) | **Agree** |
| 2 | What a valid ISBN-13 is | 13 digits, 978/979 prefix, mod-10 check digit (R1) | Same (§1) | **Agree** |
| 3 | How ISBNs are stored | As text (R1) | As text (§1) | **Agree** |
| 4 | When a repair is really a guess | Formatting and padding are certain. Back-calculating a damaged digit is a guess and is never done (R2, R3, R5, R8). | A repair is certain only when the result passes its check digit **and** does not contradict the other column (§2) | **Agree.** Both repair only what the check digit confirms. Colt states the "does not contradict" condition outright; Jeremy reaches the same point through R9. |

## 2. How each kind of ISBN problem is handled

| # | Problem | Jeremy | Colt | Verdict |
|---|---|---|---|---|
| 5 | Leading zeros dropped from ISBN-10 | Pad to 10 if the result is valid; warn (R3) | Same (§2) | **Agree** |
| 6 | Lowercase `x` at the end | Make uppercase; warn (R2) | Same, only if the result passes (§2) | **Agree** |
| 7 | Hyphens or spaces | Remove; warn (R2) | Same, only if the result passes (§2) | **Agree** |
| 8 | Too short, and fails the check after padding | **Reject the row** (R3, R8) | **Load without ISBN** + warn (§2) | **Disagree** |
| 9 | Wrong check digit in the ISBN-10 | **Reject the row** (R8) | **Load without that ISBN** + warn (§2) | **Disagree** |
| 10 | Wrong check digit in a 13-digit, 978/979 ISBN-13 | **Reject the row** (R8) | **Load without that ISBN** + warn (§2) | **Disagree** |
| 11 | A letter in the middle of the `isbn` value (e.g. `04390A3483`) | **Reject the row** (R8) | **Load without ISBN** + warn (§2) | **Disagree** |
| 12 | A letter in the `isbn13` value | **Reject the row** (Q17) | A "broken" value: keep the other column's ISBN if valid, otherwise load without ISBN; warn (§7.9) | **Disagree** |
| 13 | Wrong length after cleaning (e.g. 11 digits) | **Reject the row** (R8) | **Load without ISBN** + warn (§2) | **Disagree** |
| 14 | A 10-digit value that fails as an ISBN-10 but passes as `978` + value ("978 cut off") | Not named. It falls under "wrong check digit": **reject** (R8). | **Load without ISBN** + warn (§2) | **Disagree** (only Colt names the case) |
| 15 | A valid ISBN-13 in the `isbn` column | Use it as the ISBN-13; warn (R4) | Same (§2) | **Agree** |
| 16 | Two different valid ISBN-13s, one in each column | **Reject** (Q5) | Not addressed (§2 covers an ISBN-10 vs an ISBN-13) | **Only Jeremy** |
| 17 | ISBN-10 and ISBN-13 both valid but different books | **Reject the row** (R9) | **Load with neither ISBN** + warn (§2) | **Disagree** |
| 18 | One column valid, the other broken (e.g. a valid ISBN-10 and an isbn13 with a bad check digit) | Any invalid value rejects the row: **reject** (R8) | **Keep the valid one**, warn about the broken one (§7.9) | **Disagree** |
| 19 | Scientific-notation ISBN-13 **with** a matching valid ISBN-10 | Rebuild from the ISBN-10; warn (R5) | Same (§2) | **Agree** |
| 20 | Scientific-notation ISBN-13 with a valid ISBN-10 that it **doesn't match** | **Rebuild from the ISBN-10** and load, with a warning that they disagreed (Q4) | **Load with neither ISBN** + warn (§7.2) | **Disagree** |
| 21 | How "matches" is decided for scientific notation | Not defined | Round the ISBN-13 built from the ISBN-10 to 12 significant digits and compare (§7.12) | **Only Colt** |
| 22 | Scientific-notation ISBN-13 **without** a valid ISBN-10 (even when only one answer fits) | Store ISBN-13 as empty, load, warn; never work backwards (R5) | Same (§2) | **Agree** |
| 23 | `isbn13` is not an ISBN at all (UPC, wrong prefix, decimal like `76783609419.0`) | Drop it; use the ISBN-10; warn (R6) | Same (§2) | **Agree** |
| 24 | Calculating the ISBN-13 from a valid ISBN-10 | Calculate; **warn** (R7, Q16) | Calculate; no warning mentioned (§1, example 1) | **Disagree** (warning only) |
| 25 | Calculating the ISBN-10 from a 978 ISBN-13 | **Calculate**; warn (R7, Q16) | **Never calculated**; the ISBN-10 is stored only if the file gave one (§7.5) | **Disagree** |
| 26 | A 979 ISBN-13 with no ISBN-10 | ISBN-10 left empty; not an error (R7) | Same (§1) | **Agree** |
| 27 | Both ISBN columns empty | Load; warn "no ISBN"; match by `book_id` (R10) | Same (§2, §3) | **Agree** |

## 3. What makes two rows the same book

| # | Decision | Jeremy | Colt | Verdict |
|---|---|---|---|---|
| 28 | The main test | Same ISBN-13 after repairs (R10) | Same (§3) | **Agree** |
| 29 | Rounded scientific-notation values used for matching | Never; they're thrown away before matching (R5) | Never compared as written (§3) | **Agree** |
| 30 | A book with no usable ISBN | Matched by supplier `book_id` (R10) | Same (§3) | **Agree** |
| 31 | ISBN already belongs to a different `book_id` (e.g. *Paper Moons*) | **Reject the row** (R11) | **Load without the ISBN** + warn, naming the other book (§3) | **Disagree** |
| 32 | `book_id` already in the database with a different ISBN-13 | Reject (R11) | Reject (§3) | **Agree** |
| 33 | The same book twice in one file | The second copy is treated as arriving again (R12) | Same (§3) | **Agree** |
| 34 | Valid ISBN but empty `book_id` | **Load** with an empty `book_id`; filled in later (Q18) | **Reject**: `book_id` missing (§4) | **Disagree** |
| 35 | No ISBN and no `book_id` | Reject (Q7) | Reject, because `book_id` is missing (§4) | **Agree** |

## 4. When a book already in the database arrives again

| # | Decision | Jeremy | Colt | Verdict |
|---|---|---|---|---|
| 36 | Nothing changed | Skip, counted as "already exists" (R12) | Same (§4) | **Agree** |
| 37 | Something changed | Update the changed fields (R13) | Same (§4) | **Agree** |
| 38 | What counts as "changed" | Any stored column, compared after repairs and conversion (Q9, Q14) | Any stored column (§7.1) | **Agree** |
| 39 | Recording old → new values for an update | Required (R13) | Not mentioned | **Only Jeremy** |
| 40 | A new value is empty but the database has a value | **Never erases**, in any column (R13) | An existing ISBN is never downgraded, and "other required fields" such as the title are never overwritten by an empty value. Other columns aren't named. (§4) | **Disagree** (Jeremy protects every column; Colt names only the ISBNs and required fields) |
| 41 | A book stored without an ISBN gets a valid ISBN later | Update (Q6) | Update (§4) | **Agree** |
| 42 | Known book whose only difference is a worse ISBN (e.g. book 25) | **Skip**, no warning (R13, Q8) | **Skip + warn** that the incoming ISBN was ignored (§7.4) | **Disagree** (warning only) |
| 43 | ISBN warnings on a skipped row | Not logged again (Q8) | Not logged again (§7.3) | **Agree** |
| 44 | Running the same file twice | No duplicates; same result (R14) | No duplicates (§4) | **Agree** |

## 5. Rows rejected for reasons other than ISBNs

| # | Decision | Jeremy | Colt | Verdict |
|---|---|---|---|---|
| 45 | Empty title | Not a reason to reject | **Reject** (§4) | **Only Colt** |
| 46 | `book_id` that isn't a whole number | Stored as empty with a warning (Q2) | **Reject** (§4) | **Disagree** |
| 47 | A line that can't be read as a CSV row (wrong number of columns) | Not addressed | **Reject** (§4) | **Only Colt** |
| 48 | A negative count | **Reject** (Q3) | Not addressed | **Only Jeremy** |
| 49 | `ratings_1`–`ratings_5` don't add up to `work_ratings_count` | **Reject**, unless a value is empty (Q3) | Not addressed | **Only Jeremy** |
| 50 | Missing or extra columns in the file | Missing = empty, extra = ignored (Q12) | Not addressed | **Only Jeremy** |

## 6. How the other columns are stored

| # | Decision | Jeremy | Colt | Verdict |
|---|---|---|---|---|
| 51 | Which columns are kept | All 23 (Q1) | All columns (§7.1) | **Agree** |
| 52 | Numbers and text | **Converted:** whole numbers, decimal for `average_rating`, `2008.0` → `2008` (Q2) | **Exactly as given:** no trimming, no number conversion (§7.6) | **Disagree** |
| 53 | A cell that should be a number but isn't, or is a fraction in a whole-number column | Stored as empty + warning (Q2, Q13) | Stored as given (§7.6) | **Disagree** |

## 7. What the report must say

| # | Decision | Jeremy | Colt | Verdict |
|---|---|---|---|---|
| 54 | When it ran and which file | Required (R15) | Required (§5) | **Agree** |
| 55 | Format of the run time | Not specified | Local time with UTC offset (§7.8) | **Only Colt** |
| 56 | Counts: read, loaded, updated, skipped, rejected | Required (R15) | Required (§5) | **Agree** |
| 57 | Number of loaded or updated rows that carry warnings | Not specified | Required (§5) | **Only Colt** |
| 58 | Check that the counts add up | Required (R15) | Required; shown in red if not (§5) | **Agree** (only Colt specifies red) |
| 59 | A one-line verdict per run | Not specified | Required (§5) | **Only Colt** |
| 60 | Runs shown newest first | Not specified | Required (§5) | **Only Colt** |
| 61 | Every rejected row: line, book_id, title, value, reason, what to do | Required (R15) | Required (§5) | **Agree** |
| 62 | Every reason for a rejected row, not just the first | Required (Q15) | Not addressed | **Only Jeremy** |
| 63 | "What to do" wording | One fixed sentence per reason (Q10) | Example given ("Ask the supplier which ISBN is correct…") | **Agree** (only Jeremy says it's one fixed sentence) |
| 64 | Every warning listed | Required (R15) | Required, with the original value and what was done (§5) | **Agree** |
| 65 | Skipped rows in the log | Not specified | Counted only, not listed one by one (§7.10) | **Only Colt** |
| 66 | Line numbers | Header is line 1 (Q11) | Header is line 1 (§7.7) | **Agree** |
| 67 | Where `books.db` and the log are created | Not specified | Next to `ingest.py` (§7.11) | **Only Colt** |

### Totals

| Verdict | Decisions |
|---|---|
| Agree | 33 |
| Disagree | 19 |
| Only Jeremy | 6 |
| Only Colt | 9 |
| **Total** | **67** |

---

## 8. Examples that would end up differently under the other student's rules

### Jeremy's examples under Colt's rules

| # | Value(s) | Jeremy's outcome | Under Colt's rules | Different? |
|---|---|---|---|---|
| 1 | `0439023483` | Load; calculate ISBN-13 | Load; calculate ISBN-13 | Same |
| 2 | `439023483` / `9.78043902348e+12` | Pad, rebuild, load + warnings | Same | Same |
| 3 | `0-450-19827-8` / `9780450198274` | Remove hyphens, load + warning | Same | Same |
| 4 | `␣162 001 4750␣` / `9781620014752` | Remove spaces, load + warning | Same | Same |
| 5 | `031200009x` / `9780312000097` | Uppercase X, load + warning | Same | Same |
| 6 | `9781982147600` in `isbn` | Use as ISBN-13; **calculate ISBN-10 `1982147601`**; load + warnings | Use as ISBN-13; **ISBN-10 stays empty**; load + warning | **Yes:** stored ISBN-10 differs |
| 7 | `9798351220413` | Load; no ISBN-10 | Same | Same |
| 8 | `1854433017` | **Reject** | **Load without ISBN** + warn | **Yes** |
| 9 | `04390A3483` | **Reject** | **Load without ISBN** + warn | **Yes** |
| 10 | `15287463097` | **Reject** | **Load without ISBN** + warn | **Yes** |
| 11 | `0439023484` | **Reject** | **Load without ISBN** + warn | **Yes** |
| 12 | `9780439023482` in `isbn13` | **Reject** | **Load without ISBN** + warn | **Yes** |
| 13 | `1555550126` / `9781555550134` | **Reject** | **Load with neither ISBN** + warn | **Yes** |
| 14 | `9.78067172365e+12`, no isbn | Load, no ISBN, warnings | Same | Same |
| 15 | `553609416` / `76783609419.0` | Drop isbn13, pad, rebuild, load + warnings | Same | Same |
| 16 | `1416524797` on *Paper Moons* (10013) | **Reject** | **Load without the ISBN** + warn | **Yes** |
| 17 | Duplicate *Lantern Keeper's Daughter* row | Skip | Same | Same |
| 18 | *1984*, rating counts changed | Update | Same | Same |
| 19 | *Deathly Hallows* (25), ISBNs blank | Skip; keep ISBN; no warning | Skip; keep ISBN; **warn** | Same outcome (skip); only the warning differs |

**9 of Jeremy's 19 examples end up differently under Colt's rules** (#6, 8–13, 16, plus the warning on #19).

### Colt's examples under Jeremy's rules

| # | Value(s) | Colt's outcome | Under Jeremy's rules | Different? |
|---|---|---|---|---|
| 1 | `043965548X` | Load | Load | Same |
| 2 | `439023483` | Pad + warn | Same | Same |
| 3 | `61120081` | Pad + warn | Same | Same |
| 4 | `031200009x` | Uppercase + warn | Same | Same |
| 5 | `0-450-19827-8` | Remove hyphens + warn | Same | Same |
| 6 | `␣162 001 4750␣` | Remove spaces + warn | Same | Same |
| 7 | `9781982147600` in `isbn` | Move; **ISBN-10 stays empty** | Move; **calculate ISBN-10 `1982147601`** + warn | **Yes:** stored ISBN-10 differs |
| 8 | `9798351220413` | Load | Same | Same |
| 9 | `9.78043902348e+12` / `439023483` | Rebuild + warn | Same | Same |
| 10 | `9.7804251888e+12`, no isbn | Load without ISBN + warn | Same | Same |
| 11 | `1854433017` | **Load without ISBN** + warn | **Reject** | **Yes** |
| 12 | `04390A3483` | **Load without ISBN** + warn | **Reject** | **Yes** |
| 13 | `15287463097` | **Load without ISBN** + warn | **Reject** | **Yes** |
| 14 | `1555550126` / `9781555550134` | **Load with neither** + warn | **Reject** | **Yes** |
| 15 | `1416913184` ("978 cut off") | **Load without ISBN** + warn | **Reject** (wrong check digit) | **Yes** |
| 16 | `76783609419.0` / `553609416` | Ignore isbn13, use ISBN-10 + warn | Same | Same |
| 17 | Both empty | Load + warn; match by book_id | Same | Same |
| 18 | `1416524797` on book_id 10013 | **Load without ISBN** + warn | **Reject** | **Yes** |
| 19 | `0306406152` | Load | Same | Same |
| 20 | `9780306406158` in `isbn13` | **Load without ISBN** + warn | **Reject** | **Yes** |
| 21 | Book 25, ISBNs empty in batch 2 | Skip; keep ISBN; **warn** | Skip; keep ISBN; no warning | Same outcome (skip); only the warning differs |
| 22 | Book 106, identical | Skip | Same | Same |

**9 of Colt's 22 examples end up differently under Jeremy's rules** (#7, 11–15, 18, 20, plus the warning on #21).

### The pattern in the differences

Almost every difference comes from the same split. When an ISBN can't be trusted:
- **Jeremy's rules reject the whole row.**
- **Colt's rules load the book without that ISBN**, with a warning.

The other differences are:
- whether an ISBN-10 is calculated from an ISBN-13;
- what happens when a damaged scientific-notation ISBN-13 doesn't match the ISBN-10;
- whether a skipped book with a worse ISBN gets a warning.

# Week 4 Assignment

This is my Module 4 assignment for MSAI-5523.

**Partner:** Claude (Anthropic's AI assistant, used through Claude Code). My assigned partner, Colt Pingilley, was removed by my professor, and Claude acts as my partner for this assignment.

## 1. Open the Terminal and go to this folder

Press **⌘ Command + Space**, type **Terminal**, and press **Return**. Then copy this line into the Terminal and press **Return**:

```bash
cd ~/Desktop/"grad school"/assignments/"language-of-computation:week1-assingment"/week4-assignment
```

In Finder this folder shows as **Desktop › grad school › assignments › language-of-computation/week1-assingment › week4-assignment**. Finder shows a `/` in the folder name, but the Terminal sees it as a `:`, which is why the command uses a colon. If the line doesn't work, type `cd ` (with a space after it), drag the **week4-assignment** folder from Finder into the Terminal window, and press **Return**.

## 2. Run the tests

The tests are in `test_ingest.py` and use **pytest**. They never touch `books.db` or `ingestion-log.json`: each test uses its own `test.db` in a temporary folder and deletes it afterwards.

Install pytest (once):

```bash
python3 -m pip install --user pytest
```

Run the tests:

```bash
python3 -B -m pytest -v -p no:cacheprovider
```

To run them and also save what the Terminal prints to a file, use `tee` with the file name. Before changing `ingest.py`:

```bash
python3 -B -m pytest -v -p no:cacheprovider 2>&1 | tee test-results-before.txt
```

After changing `ingest.py`:

```bash
python3 -B -m pytest -v -p no:cacheprovider 2>&1 | tee test-results.txt
```

(`-B` and `-p no:cacheprovider` stop Python and pytest from leaving cache folders behind.)

## 3. Run the ingestion

`ingest.py` loads a books CSV file into `books.db`, following `rules.md`, and adds an entry to `ingestion-log.json` for each run. Start from nothing by deleting the database and the log if they exist:

```bash
rm -f books.db ingestion-log.json
```

Then run each command, in this order:

```bash
python3 ingest.py books.csv
```

```bash
python3 ingest.py books.csv
```

```bash
python3 ingest.py books-batch2.csv
```

After each run the Terminal prints how many rows were read, loaded, updated, skipped (already exist) and rejected, and whether the counts add up.

## 4. Open the report

```bash
open report.html
```

Click **Open ingestion-log.json** and choose `ingestion-log.json` from this folder. The runs are shown newest first.

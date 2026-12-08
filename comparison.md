# Comparison of my books.db with my partner's

**Result: the two databases hold the same data.**

| Database | Books |
|---|---|
| Mine (`books.db`) | 9,986 |
| Partner's (`partner/books.db`) | 9,986 |

## How the comparison was done

- **Partner:** Claude. Its database was built by a separate ingestion script written from the agreed `rules.md`, run on the same `books.csv` (twice) and `books-batch2.csv`.
- **Same book:** two rows are the same book when they have the same ISBN-13 (rule 10). A book with no ISBN-13 is paired by `book_id` instead.
  In my database 9,285 books were paired by ISBN-13 and 701 by `book_id`.
- **Columns compared:** all 23 CSV columns, each with the column of the same name: `book_id`, `goodreads_book_id`, `best_book_id`, `work_id`, `books_count`, `isbn`, `isbn13`, `authors`, `original_publication_year`, `original_title`, `title`, `language_code`, `average_rating`, `ratings_count`, `work_ratings_count`, `work_text_reviews_count`, `ratings_1`, `ratings_2`, `ratings_3`, `ratings_4`, `ratings_5`, `image_url`, `small_image_url`.
- **Left out:** `id` (mine) and `row_id` (partner's). They are each script's internal row number, not book data. Neither database has a column recording when a row was loaded.
- Values are compared exactly, including their type (for example `2008` and `2008.0`, or empty and `""`, count as different).

## Differences

- Books only in mine: **0**
- Books only in my partner's: **0**
- Books in both with a different value: **0** (0 values)

None. Every book is in both databases, and every one of the 23 columns has the same value in both.

## Why our data differs

my data is unique in that my partner was claude.  the idea of comparing my data to my partner's is kind of lost here since claude was working off of the same data.  both scripts ran off of the same two files. i do feel like i'm understanding the concept and how we got here though.

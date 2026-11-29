# Book Ratings Insights

What makes readers like a book? This project explores the
[goodbooks-10k](https://github.com/zygmuntz/goodbooks-10k) dataset (10,000 books
and about 6 million user ratings from Goodreads) to study how genre, publication
year, popularity, series and authors relate to the appreciation of a book, and
how readers themselves rate.

Project for the Python module of *Coding for Data Science and Data Management*,
Università degli Studi di Milano, A.Y. 2026/27.

## Research Questions

**Books**

1. Do certain genres consistently receive higher ratings than others?
2. Are older books rated differently from newly released ones?
3. Is popularity the same as appreciation? Do the most-read books receive higher
   ratings?

**Authors and series**

4. When a series continues, are the subsequent books in the series rated higher
   or lower than the first book?
5. How do the ratings an author receives from readers vary across their body of
   work?

**Readers**

6. How do readers rate books? Are users who rate a large number of books
   stricter or more consistent than those who read only occasionally?

## Main Results

| Question | Short answer |
|---|---|
| 1. Genres | **Yes, moderately.** Comics, poetry and children's books are rated higher, literary fiction, humor and horror lower. The genre explains about 13% of the variability of the ratings. |
| 2. Publication year | **Not really.** The era explains only about 1% of the variability. The oldest books are rated slightly lower because most of them are classics. |
| 3. Popularity | **No.** The number of ratings is almost unrelated to the rating. The most popular books only avoid the lowest ratings. |
| 4. Series | **Rated higher, but by fewer readers.** The last main book of a series is rated about 0.12 stars higher than the first one, but fewer and fewer readers rate the books as the series goes on. |
| 5. Authors | **Very stable.** The author explains about 58% of the variability, much more than the genre. Standalone books tend to be rated slightly lower along a career. |
| 6. Readers | **Generous.** About 70% of the ratings are 4 or 5 stars. Users who rate many books are slightly harsher, but not more consistent. |

A common thread is **self-selection**: readers choose what they read and rate
what they chose, so the ratings describe how much a book is liked by the people
who decided to read it, not by readers in general. The dataset only contains
popular books and active users, and the results are associations, not causal
effects. The full discussion, with the statistical tests and the limitations,
is in the notebook.

## Data

| File | Content |
|---|---|
| `books.csv` | metadata of the 10,000 books (authors, title, year, average rating, ...) |
| `ratings.csv` | user ratings, from 1 to 5 (~6 million rows, ~70 MB) |
| `tags.csv` | tag id → tag name |
| `book_tags.csv` | tags (user shelves/genres) assigned to each book, with counts |

Ratings are linked to books through `book_id`, while tags are linked through
`goodreads_book_id`.

The data files (about 90 MB) are not stored in this repository: the code
downloads them into `data/` the first time it runs, from a fixed commit of the
goodbooks-10k repository, so the results are always computed on the same data.

## Project Structure

```
book-ratings-insights/
├── README.md
├── requirements.txt
├── .gitignore
├── data/                     # downloaded data (not tracked by Git)
├── bookinsights/             # the package: all the logic of the project
│   ├── __init__.py
│   ├── data.py               # download and load the data
│   ├── cleaning.py           # clean the data and derive genres, eras, series
│   ├── analysis.py           # statistics
│   └── plots.py              # charts
├── notebooks/
│   └── walkthrough.ipynb     # step-by-step presentation of the analysis
├── app.py                    # Streamlit app: home page and navigation
├── app_data.py               # cached data and helpers shared by the app pages
├── pages/                    # the other pages of the app
│   ├── books.py              # genres, publication years, popularity
│   ├── authors_and_series.py # series and authors
│   └── readers.py            # readers
├── assets/                   # style and animations of the app
└── .streamlit/
    └── config.toml           # colors and fonts of the app
```

The notebook and the app only call the functions of the `bookinsights` package:
they contain no analysis of their own.

## Setup

Requires Python 3.12 or later. Check the version with `python3 --version`: on
macOS, `python3` may still be the older Python of the system. In that case, use
the newer version explicitly when creating the environment, e.g.
`python3.13 -m venv .venv`.

```bash
git clone https://github.com/mbeyzademirkubuz/book-ratings-insights.git
cd book-ratings-insights
python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Both the notebook and the app download the data automatically the first time
they run, so an internet connection is needed only once.

**Notebook.** The full analysis, step by step, with the statistical tests,
the conclusions and the limitations:

```bash
jupyter lab notebooks/walkthrough.ipynb
```

Then run all the cells (*Run → Run All Cells*).

**Streamlit app.** An interactive tour of the results, where you can explore a
single genre, series, author or reader:

```bash
streamlit run app.py
```

The app opens in the browser at <http://localhost:8501>. Use the bar at the top
to move between its pages:

| Page | What you can do |
|---|---|
| **Home** (`app.py`) | See the covers of the most rated books, the size of the data and the distribution of the average ratings, and read a short answer to each question, with a link to the page that explores it. |
| **Books** (`pages/books.py`) | Compare the ratings by genre or by publication era (optionally leaving out the classics), with the Kruskal-Wallis test; list the highest rated or most rated books of a genre; split the books into popularity groups and check the Spearman correlation between popularity and rating. |
| **Authors and series** (`pages/authors_and_series.py`) | Follow how the ratings change along a series, with the Wilcoxon signed-rank test, and look at a single series book by book; follow the ratings along an author's career, for all the books or the standalone ones only, and look at the books of a single author. |
| **Readers** (`pages/readers.py`) | See how the stars are distributed, compare users who rate many books with the others, and look up a single reader, with the books where they disagree most with the average. |

**Package.** The functions can also be used directly from Python, for example:

```python
from bookinsights.data import download_data, load_books, load_book_tags, load_tags
from bookinsights.cleaning import clean_books
from bookinsights.analysis import summarize_by_group

download_data()
books = clean_books(load_books(), load_book_tags(), load_tags())
summarize_by_group(books, "genre")
```

## Libraries

- `pandas`: data loading and manipulation
- `numpy`, `scipy`: numerical and statistical computations
- `matplotlib`: visualisation
- `requests`: download of the data files
- `jupyterlab`: presentation notebook
- `streamlit`: interactive web application

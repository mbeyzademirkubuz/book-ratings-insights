"""Data and small helpers shared by the pages of the Streamlit app.

The loading functions are cached, so the data are downloaded, read and cleaned
only once, and not every time the user moves a slider or changes page.
"""

import matplotlib.pyplot as plt
import streamlit as st

from bookinsights.analysis import (
    compare_series_to_first,
    rating_shares,
    summarize_users,
)
from bookinsights.cleaning import clean_books
from bookinsights.data import (
    download_data,
    load_book_tags,
    load_books,
    load_ratings,
    load_tags,
)


def stop_with_error(message, err):
    """Show a clear message instead of the Python error, and stop the page.

    Without the data no page can be drawn, so the reader is told what went
    wrong and what to do. Errors are not cached by Streamlit: once the problem
    is solved, reloading the page tries again.
    """
    st.error(f"{message}\n\nDetails: {err}", icon="⚠️")
    st.stop()


@st.cache_resource(show_spinner="Downloading the data (only the first time)...")
def get_data_files():
    """Download the data files that are not yet local and return their paths."""
    try:
        return download_data()
    except RuntimeError as err:
        stop_with_error(
            "The data could not be downloaded, so the app cannot start. "
            "Check your internet connection and reload the page.",
            err,
        )


# Message for a data file that exists but cannot be read
DAMAGED_FILE = (
    "A data file is damaged and cannot be read. Delete the data folder and "
    "reload the page: the app will download the data again."
)


@st.cache_data(show_spinner="Loading and cleaning the books...")
def get_books():
    """Return the clean table of the books, one row per book."""
    get_data_files()
    try:
        tables = load_books(), load_book_tags(), load_tags()
    except ValueError as err:
        stop_with_error(DAMAGED_FILE, err)
    books = clean_books(*tables)
    # About a third of the books have a "no photo" placeholder instead of a
    # cover: those are left empty in the tables
    books["cover"] = books["image_url"].mask(books["image_url"].str.contains("nophoto"))
    return books


# The ratings are only read, never modified, so they are cached as a shared
# resource: cache_data would copy the 6 million rows at every access
@st.cache_resource(show_spinner="Loading the ratings...")
def get_ratings():
    """Return the table of the ratings, one row per rating."""
    get_data_files()
    try:
        return load_ratings()
    except ValueError as err:
        stop_with_error(DAMAGED_FILE, err)


@st.cache_data(show_spinner="Describing the users...")
def get_users():
    """Return how each user rates, one row per user."""
    return summarize_users(get_ratings(), get_books())


@st.cache_data
def get_rating_shares():
    """Return the share of the ratings with each number of stars."""
    return rating_shares(get_ratings())


@st.cache_data
def get_series():
    """Return the comparison of each book of a series with the first book."""
    return compare_series_to_first(get_books())


def add_covers(table):
    """Add the ``cover`` of each book to a table with the same index as the books."""
    return table.assign(cover=get_books().loc[table.index, "cover"])


# Column of the tables that shows the cover of the book, with rows tall enough
# to see it
COVER_COLUMN = st.column_config.ImageColumn("", width=44)
COVER_ROW_HEIGHT = 60


def table_height(n_rows, max_rows=10):
    """Return the height in pixels of a table with covers that shows ``n_rows``.

    Longer tables show ``max_rows`` rows and scroll.
    """
    header = 38
    return header + COVER_ROW_HEIGHT * min(n_rows, max_rows)


def show_figure(fig):
    """Show a matplotlib figure in the page and free its memory.

    The background of the figure is transparent, so that it takes the color of
    the page.
    """
    fig.patch.set_alpha(0)
    for ax in fig.axes:
        ax.patch.set_alpha(0)
    st.pyplot(fig)
    plt.close(fig)


def format_p_value(p_value):
    """Write a p-value in a readable way, e.g. ``"< 0.001"`` for tiny values."""
    return "< 0.001" if p_value < 0.001 else f"{p_value:.3f}"

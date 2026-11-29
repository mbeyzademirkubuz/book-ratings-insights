"""Streamlit app: an interactive tour of the goodbooks-10k ratings.

Run it from the project folder with ``streamlit run app.py``.
"""

from html import escape
from pathlib import Path

import streamlit as st

from app_data import get_books, get_ratings, show_figure
from bookinsights.plots import plot_rating_distribution

st.set_page_config(page_title="Book Ratings Insights", page_icon="📚")
# Extra style and animations, shared by all the pages
ASSETS = Path(__file__).parent / "assets"
st.html(ASSETS / "style.css")

# The six answers of the home page, each with a link to the page that explores it
ANSWERS = [
    {
        "icon": "🎭",
        "topic": "Genres",
        "answer": "Yes, moderately",
        "text": (
            "Comics, poetry and children's books are rated higher, literary fiction, "
            "humor and horror lower. The genre explains about 13% of the variability."
        ),
        "page": "books",
    },
    {
        "icon": "🕰️",
        "topic": "Publication year",
        "answer": "Not really",
        "text": (
            "The era explains only about 1% of the variability. The oldest books are "
            "rated slightly lower because most of them are classics."
        ),
        "page": "books",
    },
    {
        "icon": "🔥",
        "topic": "Popularity",
        "answer": "No",
        "text": (
            "The number of ratings is almost unrelated to the rating. The most popular "
            "books only avoid the lowest ratings."
        ),
        "page": "books",
    },
    {
        "icon": "📚",
        "topic": "Series",
        "answer": "Higher, but by fewer readers",
        "text": (
            "The last book of a series is rated about 0.12 stars higher than the first, "
            "but fewer and fewer readers rate the books as the series goes on."
        ),
        "page": "authors",
    },
    {
        "icon": "✍️",
        "topic": "Authors",
        "answer": "Very stable",
        "text": (
            "The author explains about 58% of the variability, much more than the "
            "genre. Standalone books tend to be rated slightly lower along a career."
        ),
        "page": "authors",
    },
    {
        "icon": "⭐",
        "topic": "Readers",
        "answer": "Generous",
        "text": (
            "About 70% of the ratings are 4 or 5 stars. Users who rate many books are "
            "slightly harsher, but not more consistent."
        ),
        "page": "readers",
    },
]


def show_covers(books, n_books=8):
    """Show the covers of the most rated books side by side."""
    top = books.dropna(subset=["cover"]).nlargest(n_books, "work_ratings_count")
    images = "".join(
        f'<img class="cover" src="{escape(row.cover)}" alt="{escape(row.title)}" '
        f'title="{escape(row.title)}">'
        for row in top.itertuples()
    )
    st.html(f'<div class="covers">{images}</div>')
    st.caption(f"The {n_books} most rated books in the data.")


def home():
    """Draw the home page: the project, the data and the main answers."""
    books = get_books()
    ratings = get_ratings()

    st.title("📚 Book Ratings Insights")
    st.subheader("What makes readers like a book?", divider="red")
    show_covers(books)
    st.markdown(
        "This app explores the "
        "[goodbooks-10k](https://github.com/zygmuntz/goodbooks-10k) dataset: the "
        "10,000 most popular books on Goodreads and about 6 million ratings given "
        "by their readers. All the analysis comes from the **bookinsights** package; "
        "the pages let you explore it."
    )

    # The key gives the row a CSS class: these cards are animated when the page
    # opens, since they are already in view
    columns = st.container(key="home_numbers").columns(4)
    columns[0].metric("Books", f"{len(books):,}", border=True)
    columns[1].metric("Ratings", f"{len(ratings) / 1e6:.1f} M", border=True)
    columns[2].metric("Readers", f"{ratings['user_id'].nunique():,}", border=True)
    columns[3].metric("Genres", books["genre"].nunique(), border=True)

    st.header("How are the books rated?")
    show_figure(plot_rating_distribution(books))
    st.markdown(
        "The average ratings are concentrated in a narrow range: most books are "
        "rated between 3.5 and 4.5 stars, so even a difference of 0.1 stars between "
        "two groups of books is not negligible."
    )

    st.header("Six questions, six short answers")
    for start in (0, 3):
        for column, number in zip(st.columns(3), range(start, start + 3)):
            item = ANSWERS[number]
            # The key gives the card a CSS class, used by assets/style.css
            with column.container(
                border=True, height="stretch", key=f"answer_{number}"
            ):
                st.caption(f"{item['icon']} {item['topic'].upper()}")
                st.markdown(f"**{item['answer']}**")
                st.markdown(item["text"])
                st.page_link(pages[item["page"]], label="Explore", icon="➡️")


home_page = st.Page(home, title="Home", icon="📚", default=True)
pages = {
    "books": st.Page("pages/books.py", title="Books", icon="📖"),
    "authors": st.Page(
        "pages/authors_and_series.py", title="Authors and series", icon="✍️"
    ),
    "readers": st.Page("pages/readers.py", title="Readers", icon="⭐"),
}

# The pages are listed in a bar at the top, so there is no sidebar
st.navigation([home_page, *pages.values()], position="top").run()

# The script that reveals the elements as they scroll into view. It comes after
# the page, so that its empty element does not add space at the top.
st.html(
    f"<script>{(ASSETS / 'animations.js').read_text(encoding='utf-8')}</script>",
    unsafe_allow_javascript=True,
)

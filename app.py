"""Streamlit interface for discovering and comparing MovieLens movies."""


import pandas as pd
import streamlit as st

from catalog import Catalog, Movie
from movie_data import DATA_DIR, DATA_FILES, load_catalog


@st.cache_resource(show_spinner="Loading the MovieLens catalog…")
def get_catalog(file_versions: tuple[int, ...]) -> Catalog:
    """Cache the catalog until a local dataset file is replaced."""
    return load_catalog()


def show_movies(movies: list[Movie]) -> None:
    """Display movie results in their query order with rating counts."""
    rows = [
        {
            "Movie": movie.title,
            "Genres": ", ".join(movie.genres) or "Unlisted",
            "Average / 5": movie.average_rating,
            "Ratings": movie.rating_count,
        }
        for movie in movies
    ]
    st.dataframe(
        rows,
        hide_index=True,
        width="stretch",
        column_config={"Average / 5": st.column_config.NumberColumn(format="%.2f")},
    )


def recommend_movies(catalog: Catalog) -> None:
    """Show the genre ranking and the controls that determine eligibility."""
    st.header("Find a movie by genre")
    genre_col, count_col, score_col, limit_col = st.columns([2, 1, 1, 1])
    with genre_col:
        genre = st.selectbox("Genre", catalog.genres, index=catalog.genres.index("Drama")
                             if "Drama" in catalog.genres else 0)
    with count_col:
        minimum_count = st.number_input("Minimum ratings", min_value=1, value=20)
    with score_col:
        minimum_average = st.number_input("Minimum average", 0.5, 5.0, 3.5, 0.25)
    with limit_col:
        limit = st.selectbox("Results", [5, 10, 20, 50], index=1)

    movies = catalog.recommend(genre, minimum_count, minimum_average, limit)
    st.caption("Ranked by average rating, then rating count. Filters use the full average before rounding.")
    if movies:
        show_movies(movies)
    else:
        st.info("No movies meet these filters. Lower either minimum to broaden the results.")


def compare_genres(catalog: Catalog) -> None:
    """Show how eligible movie counts and average scores vary across genres."""
    st.header("Compare genres")
    left, right = st.columns([3, 1])
    with left:
        genres = st.multiselect("Genres", catalog.genres, default=catalog.genres[:2])
    with right:
        minimum_count = st.number_input("Minimum ratings per movie", min_value=1, value=20)
    if not genres:
        st.info("Select genres to compare.")
        return

    summaries = catalog.compare_genres(genres, minimum_count)
    chart = pd.DataFrame(
        {"Genre": [item.genre for item in summaries],
         "Eligible movies": [item.eligible_count for item in summaries]}
    )
    st.bar_chart(chart, x="Genre", y="Eligible movies", x_label="Genre", y_label="Eligible movies")
    st.dataframe(
        [{"Genre": item.genre, "Movies in catalog": item.catalog_count,
          "Eligible movies": item.eligible_count, "Mean movie rating / 5": item.average_movie_rating}
         for item in summaries],
        hide_index=True,
        width="stretch",
        column_config={"Mean movie rating / 5": st.column_config.NumberColumn(format="%.2f")},
    )
    st.caption("Each eligible movie counts once per genre. Genre averages give each eligible movie equal weight.")


def search_titles(catalog: Catalog) -> None:
    """Find movies by title, including titles that have no ratings."""
    st.header("Look up a title")
    query = st.text_input("Title contains", placeholder="e.g. Toy Story")
    if not query.strip():
        return

    movies = catalog.search(query)
    if movies:
        st.caption("Up to 50 matches in alphabetical order. A blank average means the movie is unrated.")
        show_movies(movies)
    else:
        st.info("No matching titles. Try a shorter title or a different spelling.")


def main() -> None:
    """Load the dataset and render one exploration view."""
    st.set_page_config(page_title="MovieLens Explorer", layout="wide")
    st.title("MovieLens Explorer")
    try:
        versions = tuple((DATA_DIR / name).stat().st_mtime_ns for name in DATA_FILES)
        catalog = get_catalog(versions)
    except FileNotFoundError:
        st.error("MovieLens data is missing. Run the following command in the project folder.")
        st.code("python fetch_data.py", language="bash")
        st.stop()
    except (OSError, ValueError) as error:
        st.error(f"Could not load MovieLens data. Run the fetch command again. {error}")
        st.stop()

    st.caption(f"{catalog.movie_count:,} movies · {catalog.rating_count:,} ratings · MovieLens Latest Small")
    views = {"Recommendations": recommend_movies, "Genre comparison": compare_genres,
             "Title search": search_titles}
    selected = st.radio("Explore", list(views), horizontal=True, label_visibility="collapsed")
    if catalog.genres or selected == "Title search":
        views[selected](catalog)
    else:
        st.info("This catalog has no genre labels. Use Title search to browse it.")


if __name__ == "__main__":
    main()

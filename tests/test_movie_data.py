"""Test the two-file MovieLens contract with small local CSV inputs."""

import pytest

from movie_data import load_catalog


@pytest.fixture
def data_dir(tmp_path):
    """Write quoted titles, multiple genres, and a movie with no ratings."""
    (tmp_path / "movies.csv").write_text(
        'movieId,title,genres\n1," Amélie, Le (2001) ",Romance| Comedy |Romance\n'
        '2,Unrated title,(no genres listed)\n',
        encoding="utf-8",
    )
    (tmp_path / "ratings.csv").write_text(
        "userId,movieId,rating,timestamp\n10,1,4.5,0\n19,1,3.0,0\n",
        encoding="utf-8",
    )
    return tmp_path


def test_load_joins_by_movie_id_and_preserves_unrated_titles(data_dir):
    """Check UTF-8, CSV quoting, normalized genres, and rating aggregation."""
    catalog = load_catalog(data_dir)
    rated = catalog.search("AMÉLIE")[0]
    unrated = catalog.search("Unrated")[0]
    assert (catalog.movie_count, catalog.rating_count) == (2, 2)
    assert rated.title == "Amélie, Le (2001)"
    assert rated.genres == ("Romance", "Comedy")
    assert (rated.rating_count, rated.average_rating) == (2, 3.75)
    assert (unrated.genres, unrated.rating_count, unrated.average_rating) == ((), 0, None)
    assert catalog.recommend("Romance", 1, 3, 10) == [rated]


@pytest.mark.parametrize(
    ("line", "message"),
    [("10,999,4.0,0", "unknown movie ID"), ("10,1,3.3,0", "half-star step"),
     ("10,1,nan,0", "half-star step")],
)
def test_load_reports_invalid_rating_rows(data_dir, line, message):
    """Reject invalid rating rows instead of dropping them silently."""
    (data_dir / "ratings.csv").write_text(f"userId,movieId,rating,timestamp\n{line}\n")
    with pytest.raises(ValueError, match=f"ratings.csv line 2: .*{message}"):
        load_catalog(data_dir)


def test_load_rejects_missing_columns(data_dir):
    """Detect a CSV that has no rating column."""
    (data_dir / "ratings.csv").write_text("movieId,userId\n1,10\n")
    with pytest.raises(ValueError, match="ratings.csv is missing a required column"):
        load_catalog(data_dir)

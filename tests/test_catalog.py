"""Test recommendation ranking, genre summaries, and title lookup."""

import pytest

from catalog import Catalog, Movie


@pytest.fixture
def catalog():
    """Provide an adversarial ordering with ties and ineligible high scorers."""
    return Catalog([
        Movie(14, "Borderline", ("Drama",), 51, 4.49),
        Movie(11, "Second Tie", ("Drama",), 30, 4.5),
        Movie(7, "Few Votes", ("Drama",), 2, 5.0),
        Movie(18, "Lower Count", ("Drama",), 20, 4.5),
        Movie(1, "Wrong Genre", ("Comedy",), 100, 5.0),
        Movie(3, "Best Average", ("Drama",), 20, 4.75),
        Movie(9, "First Tie", ("Drama", "Comedy"), 30, 4.5),
        Movie(20, "Unrated Drama", ("Drama",), 0, None),
    ])


def test_recommend_filters_then_ranks_before_limiting(catalog):
    """Detect premature slicing, wrong filters, and all three ranking errors."""
    first_three = catalog.recommend("Drama", minimum_count=20, minimum_average=4.5, limit=3)
    all_matches = catalog.recommend("Drama", minimum_count=20, minimum_average=4.5, limit=10)
    assert [movie.movie_id for movie in first_three] == [3, 9, 11]
    assert [movie.movie_id for movie in all_matches] == [3, 9, 11, 18]


def test_recommend_returns_empty_when_no_movie_qualifies(catalog):
    """Support a known genre with no eligible movies and a missing genre."""
    assert catalog.recommend("Drama", 200, 0.5, 10) == []
    assert catalog.recommend("Horror", 1, 0.5, 10) == []


def test_compare_uses_one_mean_per_movie_and_excludes_unrated(catalog):
    """Count every genre membership and weight each eligible movie equally."""
    comedy, drama = catalog.compare_genres(["Comedy", "Drama"], minimum_count=20)
    assert (comedy.catalog_count, comedy.eligible_count) == (2, 2)
    assert comedy.average_movie_rating == pytest.approx(4.75)
    assert (drama.catalog_count, drama.eligible_count) == (7, 5)
    assert drama.average_movie_rating == pytest.approx((4.49 + 4.5 + 4.5 + 4.75 + 4.5) / 5)
    empty = catalog.compare_genres(["Drama"], minimum_count=100)[0]
    assert empty.eligible_count == 0
    assert empty.average_movie_rating is None


def test_search_is_case_insensitive_sorted_and_includes_unrated(catalog):
    """Keep unrated movies searchable and apply the limit after title sorting."""
    assert [movie.title for movie in catalog.search("  TiE ")] == ["First Tie", "Second Tie"]
    assert [movie.movie_id for movie in catalog.search("tie", limit=1)] == [9]
    assert catalog.search("unrated")[0].average_rating is None
    assert catalog.search("  ") == []
    assert catalog.search("missing title") == []


def test_movie_rejects_an_unrated_movie_with_an_average():
    """Protect the invariant used by ranking and summaries."""
    with pytest.raises(ValueError, match="count and average"):
        Movie(1, "Contradictory", ("Drama",), 0, 4.5)

"""Read MovieLens CSV files and join rating aggregates to movie metadata."""

import csv
from pathlib import Path

from catalog import Catalog, Movie

DATA_DIR = Path(__file__).resolve().parent / "data" / "ml-latest-small"
DATA_FILES = ("movies.csv", "ratings.csv")


def load_catalog(data_dir: Path = DATA_DIR) -> Catalog:
    """Load the catalog and raise an error when CSV data violates the contract."""
    movies = {}
    with (data_dir / "movies.csv").open(encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source)
        if not {"movieId", "title", "genres"}.issubset(rows.fieldnames or ()):
            raise ValueError("movies.csv is missing a required column.")
        for row in rows:
            try:
                movie_id = int(row["movieId"])
                if movie_id in movies:
                    raise ValueError(f"duplicate movie ID {movie_id}")
                title = row["title"].strip()
                labels = row["genres"].strip()
                genres = () if labels == "(no genres listed)" else tuple(
                    dict.fromkeys(label.strip() for label in labels.split("|"))
                )
                movies[movie_id] = (title, genres)
            except (AttributeError, TypeError, ValueError) as error:
                raise ValueError(f"movies.csv line {rows.line_num}: {error}") from error

    if not movies:
        raise ValueError("movies.csv contains no movies.")

    totals: dict[int, float] = {}
    counts: dict[int, int] = {}
    with (data_dir / "ratings.csv").open(encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source)
        if not {"movieId", "rating"}.issubset(rows.fieldnames or ()):
            raise ValueError("ratings.csv is missing a required column.")
        for row in rows:
            try:
                movie_id = int(row["movieId"])
                rating = float(row["rating"])
                if movie_id not in movies:
                    raise ValueError(f"unknown movie ID {movie_id}")
                if not 0.5 <= rating <= 5 or not (rating * 2).is_integer():
                    raise ValueError("rating must be a half-star step between 0.5 and 5")
            except (TypeError, ValueError) as error:
                raise ValueError(f"ratings.csv line {rows.line_num}: {error}") from error

            totals[movie_id] = totals.get(movie_id, 0.0) + rating
            counts[movie_id] = counts.get(movie_id, 0) + 1

    return Catalog(
        Movie(movie_id, title, genres, counts.get(movie_id, 0),
              totals[movie_id] / counts[movie_id] if movie_id in counts else None)
        for movie_id, (title, genres) in movies.items()
    )

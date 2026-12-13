"""Movie records and queries over a catalog indexed by genre."""

from dataclasses import dataclass
from statistics import mean
from typing import Iterable, Optional


@dataclass(frozen=True)
class Movie:
    """Represent one movie with a positive ID, a title, and unique genres.

    The rating count is nonnegative. The average is None exactly when the
    count is zero; a rated movie's average is between 0.5 and 5 inclusive.
    """

    movie_id: int
    title: str
    genres: tuple[str, ...]
    rating_count: int
    average_rating: Optional[float]

    def __post_init__(self) -> None:
        if self.movie_id < 1 or not self.title.strip():
            raise ValueError("A movie needs a positive ID and a title.")
        if any(not genre.strip() for genre in self.genres):
            raise ValueError("Genre labels must be nonempty.")
        if len(set(self.genres)) != len(self.genres):
            raise ValueError("Genre labels must be unique within a movie.")
        if self.rating_count < 0 or (self.average_rating is None) != (self.rating_count == 0):
            raise ValueError("Rating count and average must agree.")
        if self.average_rating is not None and not 0.5 <= self.average_rating <= 5:
            raise ValueError("Average rating must be between 0.5 and 5.")


@dataclass(frozen=True)
class GenreSummary:
    """Summarize a genre after applying a shared minimum-rating-count filter."""

    genre: str
    catalog_count: int
    eligible_count: int
    average_movie_rating: Optional[float]


class Catalog:
    """Store unique movies and map each genre to its catalog members."""

    def __init__(self, movies: Iterable[Movie]) -> None:
        self._movies: dict[int, Movie] = {}
        self._by_genre: dict[str, list[Movie]] = {}
        for movie in movies:
            if movie.movie_id in self._movies:
                raise ValueError(f"Duplicate movie ID {movie.movie_id}.")
            self._movies[movie.movie_id] = movie
            for genre in movie.genres:
                self._by_genre.setdefault(genre, []).append(movie)
        self.genres = tuple(sorted(self._by_genre))
        self.movie_count = len(self._movies)
        self.rating_count = sum(movie.rating_count for movie in self._movies.values())

    def recommend(
        self, genre: str, minimum_count: int, minimum_average: float, limit: int
    ) -> list[Movie]:
        """Filter a genre bucket and rank by average, rating count, and ID."""
        qualified = []
        for movie in self._by_genre.get(genre, ()):
            average = movie.average_rating
            if average is not None and movie.rating_count >= minimum_count and average >= minimum_average:
                qualified.append((-average, -movie.rating_count, movie.movie_id, movie))
        qualified.sort()
        return [movie for _, _, _, movie in qualified[:limit]]

    def compare_genres(self, genres: Iterable[str], minimum_count: int) -> list[GenreSummary]:
        """Compute an equally weighted mean over the eligible movies in each genre."""
        summaries = []
        for genre in genres:
            movies = self._by_genre.get(genre, ())
            averages = [
                movie.average_rating
                for movie in movies
                if movie.average_rating is not None and movie.rating_count >= minimum_count
            ]
            summaries.append(
                GenreSummary(genre, len(movies), len(averages), mean(averages) if averages else None)
            )
        return summaries

    def search(self, query: str, limit: int = 50) -> list[Movie]:
        """Find a case-insensitive title substring and order matches by title and ID."""
        needle = query.strip().casefold()
        if not needle:
            return []
        matches = [movie for movie in self._movies.values() if needle in movie.title.casefold()]
        matches.sort(key=lambda movie: (movie.title.casefold(), movie.movie_id))
        return matches[:limit]

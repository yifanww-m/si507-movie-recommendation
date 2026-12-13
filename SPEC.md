# MovieLens Explorer specification

## 1. What the system claims to do

MovieLens Explorer lets a viewer browse movies using historical community ratings from MovieLens Latest Small. It offers three views.

- **Recommendations.** Pick one genre, a minimum rating count, a minimum average on the 0.5–5 scale, and a result limit. The app returns up to that limit of eligible movies, highest average first, then highest rating count, then lowest movie ID. The thresholds are inclusive. The ranking and threshold use the computed average before the table rounds it to two decimal places.
- **Genre comparison.** Select genres and a shared minimum rating count per movie. The app shows total catalog movies, eligible movie counts, and the mean of the eligible movies' individual averages for each genre. Each movie contributes once to each of its genres. A genre with zero eligible movies has a blank mean.
- **Title search.** Enter part of a title. The app trims the query, matches it case-insensitively against the MovieLens title, and displays up to 50 results in case-insensitive title order with movie ID as the tie-breaker. Results include unrated movies and movies with unlisted genres.

## 2. Data contract

The source is the University of Minnesota GroupLens [MovieLens Latest Small dataset](https://grouplens.org/datasets/movielens/latest/). The fetch script downloads the official ZIP and reads the two CSV members below. See the [upstream README](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html) for format and license.

| Input | Fields used | Cleaning, transformation, and assumptions |
| --- | --- | --- |
| `movies.csv` | `movieId`, `title`, `genres` | Movie IDs are unique positive integers. Titles are nonempty after trimming whitespace. Titles retain the year and punctuation provided by MovieLens. Genres are pipe-delimited labels. The loader trims and deduplicates labels and treats the literal `(no genres listed)` as zero genres. Such titles remain searchable. |
| `ratings.csv` | `movieId`, `rating` | A movie ID must appear in `movies.csv`. Ratings must be finite values from 0.5 to 5 in half-star increments. Each supplied row contributes once to its movie's sum and count. The average is the sum divided by the count. Movies with no rating rows have a zero count and a missing average. User IDs and timestamps are unused. |

Both files must be UTF-8 CSV with a header and MovieLens-style quoting. The loader requires the listed columns. It rejects duplicate movie IDs, unknown movie IDs in ratings, and invalid rating values. It uses the supplied rows as the historical sample and assumes upstream has already handled user-rating deduplication. The local loader can read a valid subset of the dataset. The UI uses community averages shared across viewers.

## 3. Data structure and algorithm decision

`Catalog` stores movies by ID and maintains a dictionary from each genre label to a list of movie references. A movie with several genres goes into each of its genre lists. A recommendation gets the requested list, filters it, sorts eligible entries by the tuple `(-average, -rating_count, movie_id)`, then takes the requested prefix. This order ensures a better movie can appear anywhere in the input and still reach the top of the results.

The alternative keeps the same movie records and skips the genre index. Each genre query scans the entire catalog, checking a movie's genre tuple before applying the same filter and sort. Both produce identical results. The index adds memory and one pass over genre memberships during loading, then reduces candidate inspection for repeated queries, especially small genres. For a common genre that contains nearly every movie, most of the scan work remains. Title search needs title text and scans all records under either design.

Let *M* be the number of movies, *R* the number of rating rows, *G* the total number of movie-to-genre memberships, *D* the number of distinct genres, *K* the movie count in one genre, and *E* the number of eligible recommendations. For comparison, *S* is the number of selected genres and *Kᵢ* is each selected bucket's size. For title search, *H* is the number of title matches. These bounds treat rating and genre labels as bounded-size fields, charge each checked genre membership once, and assume ordinary dictionary lookup.

| Operation | Genre dictionary | Full scan |
| --- | --- | --- |
| Read, clean, and aggregate input | O(M + R + G) time | O(M + R + G) time |
| Build the genre listings | O(M + G + D log D) time, O(G + D) extra space | O(M + G + D log D) time to collect and order labels, O(D) extra space |
| Recommend from one genre | O(1 + K + E log E) worst-case time, O(E) working space | O(M + G + E log E) worst-case time, O(E) working space |
| Compare selected genres | O(S + ΣKᵢ) time | O(S × (M + G)) time when scanning once per selected genre |
| Search by title | Scan all titles and sort *H* matches, O(M + H log H) if title and query lengths are bounded | Same |

Python's sort can finish faster on already ordered data. The table describes the worst case for ranking after the candidates have been filtered.

## 4. Falsification line

The recommendation claim is false if the first three results for Drama with a minimum of 20 ratings and a minimum average of 4.5 are anything other than movie IDs 3, 9, and 11 in that order on the fixture in `tests/test_catalog.py`.

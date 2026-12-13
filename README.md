# MovieLens Explorer

Explore community movie ratings through genre recommendations, a genre comparison chart, and title search. This SI 507 capstone uses the [MovieLens Latest Small dataset](https://grouplens.org/datasets/movielens/latest/).

## Run locally

Use Python 3.9–3.13. From a terminal:

```bash
git clone https://github.com/yifanww-m/si507-movie-recommendation.git
cd si507-movie-recommendation
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python fetch_data.py
pytest
python -m streamlit run app.py
```

On Windows PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` for the environment steps. If the browser does not open automatically, visit the local URL printed in the terminal.

If you already have the official [MovieLens ZIP](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip), the equivalent setup step is:

```bash
python fetch_data.py --archive /path/to/ml-latest-small.zip
```

Both commands write `movies.csv` and `ratings.csv` to `data/ml-latest-small/`. Tests use their own small fixtures and can also run before downloading the data.

## Explore the data

| View | Try it |
| --- | --- |
| Recommendations | Choose Drama, set the minimum to 100 ratings and a 4.0 average, and inspect the top results. |
| Genre comparison | Compare Drama and Documentary at 20 ratings per movie. The bars show the number of eligible movies. The table also shows an equally weighted mean of their movie averages. |
| Title search | Enter `Toy Story` to see matching titles, their genres, and how many votes each average represents. |

See [SPEC.md](SPEC.md) for the data contract, the algorithm and its alternative, and the falsification line. To run that one test:

```bash
pytest -q tests/test_catalog.py::test_recommend_filters_then_ranks_before_limiting
```

## Data attribution

F. Maxwell Harper and Joseph A. Konstan. 2015. *The MovieLens Datasets: History and Context*. ACM Transactions on Interactive Intelligent Systems 5(4), Article 19. [DOI](https://doi.org/10.1145/2827872). The [GroupLens dataset README](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html) contains the terms of use.

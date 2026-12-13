"""Download the two CSV files used by the project from GroupLens."""

import argparse
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

from movie_data import DATA_DIR, DATA_FILES, load_catalog

DATA_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"


def main() -> None:
    """Fetch the official archive or use a local copy of the same ZIP."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Use a previously downloaded MovieLens ZIP.")
    args = parser.parse_args()

    try:
        if args.archive is None:
            with urlopen(DATA_URL, timeout=30) as response:
                payload = response.read()
        else:
            payload = args.archive.read_bytes()

        DATA_DIR.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=DATA_DIR.parent) as temporary, ZipFile(BytesIO(payload)) as archive:
            staging = Path(temporary)
            for filename in DATA_FILES:
                (staging / filename).write_bytes(archive.read(f"ml-latest-small/{filename}"))
            catalog = load_catalog(staging)
            DATA_DIR.mkdir(exist_ok=True)
            for filename in DATA_FILES:
                (staging / filename).replace(DATA_DIR / filename)
    except (BadZipFile, KeyError, OSError, URLError, ValueError) as error:
        parser.exit(1, f"Could not prepare MovieLens data: {error}\n")

    print(f"Ready: {catalog.movie_count:,} movies and {catalog.rating_count:,} ratings in {DATA_DIR}")


if __name__ == "__main__":
    main()

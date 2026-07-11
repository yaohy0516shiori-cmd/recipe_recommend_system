import argparse
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from backend_py.coreengine.repositories.recipe_repository import PostgresRecipeRepository


DEFAULT_CSV = PROJECT_DIR / "data" / "recipes" / "recipe_utf8_sig.csv"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default=str(DEFAULT_CSV))
    args = parser.parse_args()

    PostgresRecipeRepository().import_clean_recipe(Path(args.csv))
    print("Recipes imported into PostgreSQL.")


if __name__ == "__main__":
    main()

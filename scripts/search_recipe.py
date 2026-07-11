import argparse
import json
import sys
from pathlib import Path


# this is a simple command line tool to search for recipes
PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from .vector_search import RecipeVectorSearch

def main():
    """Search for recipes."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    print("creating searcher", flush=True)
    searcher = RecipeVectorSearch()

    print("searcher created", flush=True)
    results = searcher.search(args.query, top_k=args.top_k)

    print("search finished", flush=True)

    print(json.dumps(results, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()

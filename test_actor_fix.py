"""
Test script to verify the actor duplication fix
"""

import sys
import io
import json

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from query_federation import QueryFederator
from llm_utils import llm_parse_query

print("="*80)
print("TESTING ACTOR DUPLICATION FIX")
print("="*80)

# Test with a query for Vicky Kaushal
query_text = "Show movies with Vicky Kaushal"
print(f"\nQuery: \"{query_text}\"")

# Parse query
parsed = llm_parse_query(query_text)
print(f"\nParsed Query: {json.dumps(parsed, indent=2)}")

# Execute federated query
federator = QueryFederator()
results = federator.execute_federated_query(parsed)

# Check the results
movie_data = results.get("moviedb_results", {}).get("data", [])

if movie_data:
    print(f"\n{'='*80}")
    print(f"RESULTS FOUND: {len(movie_data)} movies")
    print(f"{'='*80}")

    for i, movie in enumerate(movie_data, 1):
        print(f"\n[Movie {i}] {movie.get('movie_title', 'Unknown')}")
        print(f"  Year: {movie.get('release_year', 'N/A')}")
        print(f"  Director: {movie.get('director', 'N/A')}")

        actors = movie.get('actors', [])
        print(f"  Actors ({len(actors)}):")

        # Check for duplicates
        unique_actors = list(set(actors))
        has_duplicates = len(actors) != len(unique_actors)

        if has_duplicates:
            print(f"    ❌ WARNING: Found {len(actors) - len(unique_actors)} duplicate actor entries!")
        else:
            print(f"    ✅ All actors are unique")

        for actor in actors[:10]:  # Show first 10
            print(f"    • {actor}")

        if len(actors) > 10:
            print(f"    ... and {len(actors) - 10} more")

        locations = movie.get('locations', [])
        if locations:
            print(f"  Locations: {', '.join(locations[:3])}")

else:
    print("\n⚠️  No movies found in database for this query")
    print("\nThis could mean:")
    print("1. No movies with 'Vicky Kaushal' in the database")
    print("2. Database connection issue")
    print("3. The query filter didn't match any records")

print("\n" + "="*80)
print("TEST COMPLETE")
print("="*80)

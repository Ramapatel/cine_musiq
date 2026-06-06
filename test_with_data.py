"""
Test script with queries that should return data
"""

import sys
import io
import json

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from query_federation import QueryFederator
from results_integrator import ResultsIntegrator
from llm_utils import llm_parse_query

# Test with different queries
test_queries = [
    "Tell me everything about Chhaava",
    "Show movies with Shah Rukh Khan",
    "List songs from movies",
]

print("="*80)
print("TESTING WITH VARIOUS QUERIES")
print("="*80)

federator = QueryFederator()
integrator = ResultsIntegrator()

for i, query_text in enumerate(test_queries, 1):
    print(f"\n\n[Test {i}] Query: \"{query_text}\"")
    print("-"*80)

    # Parse query
    parsed = llm_parse_query(query_text)
    print(f"Parsed: {json.dumps(parsed, indent=2)}")

    # Federate query
    results = federator.execute_federated_query(parsed)

    # Show results count
    moviedb_count = len(results.get("moviedb_results", {}).get("data", []))
    musicdb_count = len(results.get("musicdb_results", {}).get("data", []))
    mongodb_count = len(results.get("mongodb_results", {}).get("data", []))

    print(f"\nResults: Movies={moviedb_count}, Songs={musicdb_count}, Streaming={mongodb_count}")

    # If we have results, show integration
    if moviedb_count > 0:
        print("\nIntegrating results with LLM...")
        integration = integrator.generate_comprehensive_integration(results)
        print(f"Integration Complete: {integration['total_movies_integrated']} movies processed")

        # Save this result
        with open(f"F:\\IIITD\\IIA Project\\test_result_{i}.json", "w") as f:
            json.dump(integration, f, indent=2)
        print(f"Saved to: test_result_{i}.json")
        break  # Stop after first successful query

print("\n" + "="*80)
print("TESTING COMPLETE")
print("="*80)

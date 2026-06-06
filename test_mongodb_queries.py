"""
Test MongoDB-related queries with updated descriptions
Demonstrates: short_description, long_description, ratings, reviews, streaming links
"""

from fastapi.testclient import TestClient
from app import app
import json

client = TestClient(app)

def print_header(text):
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80)

def test_mongodb_queries():
    """Test various MongoDB-related query types"""

    print_header("🎬 MONGODB QUERY TESTING - Descriptions, Ratings, Streaming")

    test_cases = [
        {
            "name": "Full Movie Details (with descriptions)",
            "query": "tell me about Chhaava",
            "expected_intent": "fetch_movie_details"
        },
        {
            "name": "Description Only",
            "query": "what is Animal movie about",
            "expected_intent": "fetch_description"
        },
        {
            "name": "Plot/Synopsis",
            "query": "plot of 3 Idiots",
            "expected_intent": "fetch_description"
        },
        {
            "name": "Streaming Links Only",
            "query": "where can I watch Pathaan",
            "expected_intent": "fetch_streaming_links"
        },
        {
            "name": "Rating and Reviews",
            "query": "rating of Jawan movie",
            "expected_intent": "fetch_rating"
        },
        {
            "name": "Reviews Query",
            "query": "reviews of Fighter",
            "expected_intent": "fetch_rating"
        },
        {
            "name": "Full Details with Actor",
            "query": "vicky kaushal movies",
            "expected_intent": "fetch_all"
        }
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'─'*80}")
        print(f"Test {i}: {test['name']}")
        print(f"{'─'*80}")
        print(f"Query: \"{test['query']}\"")
        print(f"Expected Intent: {test['expected_intent']}")

        try:
            response = client.post('/query', json={'q': test['query']})

            if response.status_code == 200:
                data = response.json()
                parsed = data.get('parsed', {})
                results = data.get('CineMusiqResult', [])

                print(f"\n✓ Parsed Successfully")
                print(f"  Intent Detected: {parsed.get('intent')}")
                print(f"  Movie Title: {parsed.get('movie_title')}")
                print(f"  Actor Name: {parsed.get('actor_name')}")

                if parsed.get('intent') == test['expected_intent']:
                    print(f"  ✅ Intent matches expected!")
                else:
                    print(f"  ⚠️  Intent mismatch (got: {parsed.get('intent')})")

                print(f"\n📊 Results: {len(results)} movies found")

                # Show first result details
                if results:
                    result = results[0]
                    print(f"\n📝 First Result: {result.get('movie_title')}")

                    # Show what data was returned based on intent
                    if 'short_description' in result:
                        desc = result['short_description']
                        print(f"  Short Description: {desc[:100] if desc else 'N/A'}...")

                    if 'long_description' in result:
                        desc = result['long_description']
                        print(f"  Long Description: {desc[:150] if desc else 'N/A'}...")

                    if 'rating' in result:
                        print(f"  Rating: {result.get('rating', 'N/A')}")

                    if 'reviews' in result:
                        reviews = result.get('reviews', [])
                        print(f"  Reviews: {len(reviews)} reviews")
                        if reviews:
                            print(f"    Sample: {reviews[0] if isinstance(reviews, list) else 'N/A'}")

                    if 'streaming_links' in result:
                        links = result.get('streaming_links', [])
                        print(f"  Streaming Links: {len(links)} platforms")
                        for link in links[:3]:
                            if isinstance(link, dict):
                                print(f"    - {link.get('platform', 'Unknown')}: {link.get('url', 'N/A')}")
                            else:
                                print(f"    - {link}")

                    if 'release_year' in result:
                        print(f"  Year: {result.get('release_year')}")

                    if 'director' in result:
                        print(f"  Director: {result.get('director')}")

                    if 'actors' in result:
                        actors = result.get('actors', [])
                        if actors:
                            print(f"  Cast: {', '.join(actors[:5])}")

            else:
                print(f"❌ Error: Status {response.status_code}")
                print(f"Response: {response.text[:200]}")

        except Exception as e:
            print(f"❌ Exception: {str(e)}")

    print_header("✅ MONGODB TESTING COMPLETE")
    print("\nMongoDB Features Tested:")
    print("  ✓ Short descriptions")
    print("  ✓ Long descriptions")
    print("  ✓ Ratings")
    print("  ✓ Reviews")
    print("  ✓ Streaming links")
    print("  ✓ Intent-based filtering (fetch_description, fetch_rating, etc.)")
    print()


if __name__ == "__main__":
    test_mongodb_queries()

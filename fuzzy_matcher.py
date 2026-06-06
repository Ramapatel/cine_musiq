"""
Fuzzy String Matching Module
Handles spelling mistakes and finds similar actor/movie names
"""

import mysql.connector
from fuzzywuzzy import process, fuzz
from typing import List, Dict, Tuple, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class FuzzyMatcher:
    """
    Handles fuzzy matching for actor names and movie titles
    """

    def __init__(self):
        self.moviedb_config = {
            "host": os.getenv("MOVIEDB_HOST"),
            "user": os.getenv("MOVIEDB_USER"),
            "password": os.getenv("MOVIEDB_PASS"),
            "database": os.getenv("MOVIEDB_NAME"),
        }

    def get_all_actor_names(self) -> List[str]:
        """Get all unique actor names from database"""
        try:
            conn = mysql.connector.connect(**self.moviedb_config)
            cur = conn.cursor()
            cur.execute("SELECT DISTINCT name FROM artists ORDER BY name")
            actors = [row[0] for row in cur.fetchall()]
            cur.close()
            conn.close()
            return actors
        except Exception as e:
            print(f"Error fetching actors: {e}")
            return []

    def get_all_movie_titles(self) -> List[str]:
        """Get all unique movie titles from database"""
        try:
            conn = mysql.connector.connect(**self.moviedb_config)
            cur = conn.cursor()
            cur.execute("SELECT DISTINCT title FROM movies ORDER BY title")
            movies = [row[0] for row in cur.fetchall()]
            cur.close()
            conn.close()
            return movies
        except Exception as e:
            print(f"Error fetching movies: {e}")
            return []

    def get_all_song_titles(self) -> List[str]:
        """Get all unique song titles from MusicDB"""
        try:
            # Connect to MusicDB
            musicdb_config = {
                "host": os.getenv("MUSICDB_HOST"),
                "user": os.getenv("MUSICDB_USER"),
                "password": os.getenv("MUSICDB_PASS"),
                "database": os.getenv("MUSICDB_NAME"),
            }
            conn = mysql.connector.connect(**musicdb_config)
            cur = conn.cursor()
            cur.execute("SELECT DISTINCT song_title FROM songs ORDER BY song_title")
            songs = [row[0] for row in cur.fetchall()]
            cur.close()
            conn.close()
            return songs
        except Exception as e:
            print(f"Error fetching songs: {e}")
            return []

    def fuzzy_match_actor(
        self,
        query_name: str,
        threshold: int = 60
    ) -> Dict:
        """
        Find best matching actor name using fuzzy matching

        Args:
            query_name: The name to search for (may have spelling mistakes)
            threshold: Minimum similarity score (0-100)

        Returns:
            Dict with:
                - exact_match: bool
                - best_match: str (best matching name)
                - confidence: int (0-100)
                - suggestions: List[Tuple[str, int]] (alternative matches)
                - needs_confirmation: bool
        """
        all_actors = self.get_all_actor_names()

        if not all_actors:
            return {
                "exact_match": False,
                "best_match": query_name,
                "confidence": 0,
                "suggestions": [],
                "needs_confirmation": False,
                "error": "Could not fetch actor names from database"
            }

        # Check for exact match first
        if query_name in all_actors:
            return {
                "exact_match": True,
                "best_match": query_name,
                "confidence": 100,
                "suggestions": [],
                "needs_confirmation": False
            }

        # Use fuzzy matching with partial ratio for better partial name matching
        # This helps match "shah rukh" to "Shah Rukh Khan"
        matches = process.extract(
            query_name,
            all_actors,
            scorer=fuzz.partial_ratio,
            limit=10
        )

        # Also try token_sort_ratio and merge results
        token_matches = process.extract(
            query_name,
            all_actors,
            scorer=fuzz.token_sort_ratio,
            limit=10
        )

        # Combine and deduplicate matches
        all_matches = {}
        for name, score in matches + token_matches:
            if name not in all_matches or score > all_matches[name]:
                all_matches[name] = score

        # Sort by score
        matches = sorted(all_matches.items(), key=lambda x: x[1], reverse=True)[:5]

        # Filter by threshold
        good_matches = [(name, score) for name, score in matches if score >= threshold]

        if not good_matches:
            return {
                "exact_match": False,
                "best_match": query_name,
                "confidence": 0,
                "suggestions": matches[:3],  # Show top 3 even if below threshold
                "needs_confirmation": True,
                "message": f"No close match found for '{query_name}'. Did you mean one of these?"
            }

        best_match, best_score = good_matches[0]

        # Check if there are multiple similar matches (within 10 points of best)
        similar_matches = [
            (name, score) for name, score in good_matches
            if score >= best_score - 10 and name != best_match
        ]

        if best_score >= 90:
            # Very high confidence, auto-correct
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": good_matches[1:4],
                "needs_confirmation": False,
                "corrected_from": query_name,
                "message": f"Auto-corrected '{query_name}' to '{best_match}'"
            }
        elif similar_matches:
            # Multiple similar matches, ask for confirmation
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": [best_match] + [name for name, _ in similar_matches],
                "needs_confirmation": True,
                "message": f"Multiple actors found similar to '{query_name}'. Please specify:"
            }
        else:
            # Good match, use it
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": good_matches[1:4],
                "needs_confirmation": False,
                "corrected_from": query_name,
                "message": f"Using '{best_match}' (matched '{query_name}' with {best_score}% confidence)"
            }

    def fuzzy_match_movie(
        self,
        query_title: str,
        threshold: int = 70
    ) -> Dict:
        """
        Find best matching movie title using fuzzy matching

        Similar to fuzzy_match_actor but for movies
        """
        all_movies = self.get_all_movie_titles()

        if not all_movies:
            return {
                "exact_match": False,
                "best_match": query_title,
                "confidence": 0,
                "suggestions": [],
                "needs_confirmation": False,
                "error": "Could not fetch movie titles from database"
            }

        # Check for exact match
        if query_title in all_movies:
            return {
                "exact_match": True,
                "best_match": query_title,
                "confidence": 100,
                "suggestions": [],
                "needs_confirmation": False
            }

        # Fuzzy matching
        matches = process.extract(
            query_title,
            all_movies,
            scorer=fuzz.token_sort_ratio,
            limit=5
        )

        good_matches = [(title, score) for title, score in matches if score >= threshold]

        if not good_matches:
            return {
                "exact_match": False,
                "best_match": query_title,
                "confidence": 0,
                "suggestions": matches[:3],
                "needs_confirmation": True,
                "message": f"No close match found for '{query_title}'. Did you mean one of these?"
            }

        best_match, best_score = good_matches[0]

        if best_score >= 90:
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": good_matches[1:4],
                "needs_confirmation": False,
                "corrected_from": query_title,
                "message": f"Auto-corrected '{query_title}' to '{best_match}'"
            }
        else:
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": good_matches[1:4],
                "needs_confirmation": False,
                "corrected_from": query_title,
                "message": f"Using '{best_match}' (matched '{query_title}' with {best_score}% confidence)"
            }

    def fuzzy_match_song(
        self,
        query_song: str,
        threshold: int = 60
    ) -> Dict:
        """
        Find best matching song title using fuzzy matching
        Lower threshold (60) because song queries often have extra lyrics/words
        """
        all_songs = self.get_all_song_titles()

        if not all_songs:
            return {
                "exact_match": False,
                "best_match": query_song,
                "confidence": 0,
                "suggestions": [],
                "needs_confirmation": False,
                "error": "Could not fetch song titles from database"
            }

        # Check for exact match
        if query_song in all_songs:
            return {
                "exact_match": True,
                "best_match": query_song,
                "confidence": 100,
                "suggestions": [],
                "needs_confirmation": False
            }

        # Use partial_ratio for songs (better for partial lyrics/words)
        matches = process.extract(
            query_song,
            all_songs,
            scorer=fuzz.partial_ratio,
            limit=10
        )

        # Also try token_sort_ratio
        token_matches = process.extract(
            query_song,
            all_songs,
            scorer=fuzz.token_sort_ratio,
            limit=10
        )

        # Combine and deduplicate
        all_matches = {}
        for song, score in matches + token_matches:
            if song not in all_matches or score > all_matches[song]:
                all_matches[song] = score

        # Sort by score
        matches = sorted(all_matches.items(), key=lambda x: x[1], reverse=True)[:5]

        good_matches = [(song, score) for song, score in matches if score >= threshold]

        if not good_matches:
            return {
                "exact_match": False,
                "best_match": query_song,
                "confidence": 0,
                "suggestions": matches[:3],
                "needs_confirmation": True,
                "message": f"No close match found for '{query_song}'. Did you mean one of these?"
            }

        best_match, best_score = good_matches[0]

        # Check if there are multiple similar matches
        similar_matches = [
            (song, score) for song, score in good_matches
            if score >= best_score - 10 and song != best_match
        ]

        if best_score >= 85:
            # Very high confidence, auto-correct
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": good_matches[1:4],
                "needs_confirmation": False,
                "corrected_from": query_song,
                "message": f"Auto-corrected '{query_song}' to '{best_match}'"
            }
        elif similar_matches and len(similar_matches) > 1:
            # Multiple similar matches, ask for confirmation
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": [best_match] + [song for song, _ in similar_matches],
                "needs_confirmation": True,
                "message": f"Multiple songs found similar to '{query_song}'. Please specify:"
            }
        else:
            # Good match, use it
            return {
                "exact_match": False,
                "best_match": best_match,
                "confidence": best_score,
                "suggestions": good_matches[1:4],
                "needs_confirmation": False,
                "corrected_from": query_song,
                "message": f"Using '{best_match}' (matched '{query_song}' with {best_score}% confidence)"
            }


# Test function
def test_fuzzy_matching():
    """Test fuzzy matching functionality"""
    matcher = FuzzyMatcher()

    print("="*80)
    print("FUZZY MATCHING TEST")
    print("="*80)

    test_cases = [
        ("vickey", "actor"),  # Spelling mistake
        ("vicky koshal", "actor"),  # Different spelling
        ("shah rukh", "actor"),  # Partial name
        ("3 idiot", "movie"),  # Missing 's'
        ("animal", "movie"),  # Exact match
    ]

    for query, query_type in test_cases:
        print(f"\nTest: '{query}' ({query_type})")
        print("-" * 80)

        if query_type == "actor":
            result = matcher.fuzzy_match_actor(query)
        else:
            result = matcher.fuzzy_match_movie(query)

        print(f"Exact Match: {result['exact_match']}")
        print(f"Best Match: {result['best_match']}")
        print(f"Confidence: {result['confidence']}%")

        if result.get('message'):
            print(f"Message: {result['message']}")

        if result['suggestions']:
            print(f"Suggestions:")
            for sugg in result['suggestions'][:3]:
                if isinstance(sugg, tuple):
                    print(f"  - {sugg[0]} ({sugg[1]}%)")
                else:
                    print(f"  - {sugg}")

        if result['needs_confirmation']:
            print("*** USER CONFIRMATION NEEDED ***")


if __name__ == "__main__":
    test_fuzzy_matching()

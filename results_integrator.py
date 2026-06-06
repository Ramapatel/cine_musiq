"""
Task 2(c): Results Integration Module
Integrates LLM results with SQL query results from federated databases
"""

from typing import Dict, List, Any
import json
from llm_utils import llm_verify_title_match
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


class ResultsIntegrator:
    """
    Integrates LLM-generated insights with structured SQL query results
    Demonstrates LLM-SQL hybrid querying for enhanced results
    """

    def __init__(self):
        self.model = genai.GenerativeModel("models/gemini-2.5-flash")
        self.integration_logs = []

    def integrate_movie_with_llm_enrichment(
        self,
        movie_data: Dict[str, Any],
        enable_enrichment: bool = True
    ) -> Dict[str, Any]:
        """
        Task 2(c): Integrates SQL movie data with LLM-generated enrichment
        """
        integrated_result = movie_data.copy()

        if not enable_enrichment:
            return integrated_result

        try:
            # LLM enrichment prompt
            prompt = f"""
Based on the following movie data from SQL database:

Title: {movie_data.get('movie_title')}
Year: {movie_data.get('release_year')}
Director: {movie_data.get('director')}
Genre: {movie_data.get('genre')}
Actors: {', '.join(movie_data.get('actors', []))}

Generate the following enrichments (respond in JSON format only):
{{
    "genre_analysis": "Brief analysis of the genre and style",
    "cast_highlights": "Notable information about the cast",
    "cultural_significance": "Cultural or industry significance",
    "audience_appeal": "Target audience and appeal factors"
}}
"""

            response = self.model.generate_content(prompt)
            text = response.text.strip()

            # Parse LLM response
            if text.startswith("```json"):
                text = text.replace("```json", "").replace("```", "")

            llm_enrichment = json.loads(text)

            # Integrate LLM results with SQL data
            integrated_result["llm_enrichment"] = llm_enrichment
            integrated_result["enrichment_source"] = "Gemini LLM"

            self.integration_logs.append({
                "movie": movie_data.get('movie_title'),
                "integration_type": "LLM Enrichment",
                "status": "success"
            })

        except Exception as e:
            integrated_result["llm_enrichment_error"] = str(e)
            self.integration_logs.append({
                "movie": movie_data.get('movie_title'),
                "integration_type": "LLM Enrichment",
                "status": "failed",
                "error": str(e)
            })

        return integrated_result

    def integrate_songs_with_llm_analysis(
        self,
        movie_title: str,
        songs_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Task 2(c): Integrates SQL songs data with LLM musical analysis
        """
        if not songs_data:
            return {
                "movie_title": movie_title,
                "songs": [],
                "llm_analysis": None
            }

        try:
            # Prepare songs info for LLM
            songs_list = "\n".join([
                f"- {s.get('song_title')} by {s.get('singer')} (Composer: {s.get('composer')})"
                for s in songs_data
            ])

            prompt = f"""
Analyze the soundtrack of the movie "{movie_title}" based on these songs:

{songs_list}

Provide analysis in JSON format:
{{
    "musical_style": "Overall musical style and genre",
    "notable_artists": "Key singers/composers and their contribution",
    "soundtrack_quality": "Brief quality assessment",
    "popular_tracks": "List most likely popular tracks"
}}
"""

            response = self.model.generate_content(prompt)
            text = response.text.strip()

            if text.startswith("```json"):
                text = text.replace("```json", "").replace("```", "")

            llm_analysis = json.loads(text)

            # Integrated result: SQL + LLM
            integrated_result = {
                "movie_title": movie_title,
                "songs": songs_data,  # SQL data
                "llm_music_analysis": llm_analysis,  # LLM insights
                "integration_method": "SQL + LLM Hybrid"
            }

            self.integration_logs.append({
                "movie": movie_title,
                "integration_type": "Songs + LLM Analysis",
                "status": "success",
                "songs_count": len(songs_data)
            })

            return integrated_result

        except Exception as e:
            self.integration_logs.append({
                "movie": movie_title,
                "integration_type": "Songs + LLM Analysis",
                "status": "failed",
                "error": str(e)
            })

            return {
                "movie_title": movie_title,
                "songs": songs_data,
                "llm_analysis_error": str(e)
            }

    def integrate_cross_database_results(
        self,
        moviedb_result: Dict[str, Any],
        musicdb_results: List[Dict[str, Any]],
        mongodb_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Task 2(c): Integrates results from all three databases using LLM
        for fuzzy matching and entity resolution
        """
        movie_title = moviedb_result.get("movie_title")

        integrated = {
            "primary_movie_data": moviedb_result,  # From MovieDB (SQL)
            "associated_songs": [],  # From MusicDB (SQL)
            "streaming_info": None,  # From MongoDB (NoSQL)
            "llm_matching_confidence": {}
        }

        # LLM-based fuzzy matching for songs
        for song in musicdb_results:
            song_movie_title = song.get("movie_title")

            # Use LLM to verify if titles match
            if song_movie_title == movie_title:
                confidence = 1.0
                match = True
            else:
                match_result = llm_verify_title_match(movie_title, song_movie_title)
                match = match_result.get("same", False)
                confidence = match_result.get("confidence", 0.0)

            if match and confidence > 0.7:
                integrated["associated_songs"].append({
                    "song_data": song,  # SQL data
                    "match_confidence": confidence,  # LLM confidence
                    "matching_method": "LLM Fuzzy Match"
                })

        # LLM-based fuzzy matching for streaming links
        if mongodb_result:
            mongo_title = mongodb_result.get("title")

            if mongo_title == movie_title:
                confidence = 1.0
                match = True
            else:
                match_result = llm_verify_title_match(movie_title, mongo_title)
                match = match_result.get("same", False)
                confidence = match_result.get("confidence", 0.0)

            if match and confidence > 0.7:
                integrated["streaming_info"] = {
                    "streaming_data": mongodb_result,  # NoSQL data
                    "match_confidence": confidence,  # LLM confidence
                    "matching_method": "LLM Fuzzy Match"
                }

        # Generate LLM summary of integrated results
        try:
            summary_prompt = f"""
Provide a comprehensive summary integrating data from three databases:

MovieDB (SQL): {json.dumps(moviedb_result, indent=2)}
MusicDB (SQL): Found {len(integrated['associated_songs'])} songs
MongoDB (NoSQL): Streaming availability: {bool(integrated['streaming_info'])}

Generate a natural language summary (2-3 sentences) that:
1. Highlights key movie information
2. Mentions music/soundtrack if available
3. Notes streaming availability
"""

            response = self.model.generate_content(summary_prompt)
            integrated["llm_integrated_summary"] = response.text.strip()

        except Exception as e:
            integrated["llm_summary_error"] = str(e)

        self.integration_logs.append({
            "movie": movie_title,
            "integration_type": "Cross-Database Integration",
            "sources_integrated": 3,
            "songs_matched": len(integrated['associated_songs']),
            "streaming_found": bool(integrated['streaming_info']),
            "status": "success"
        })

        return integrated

    def generate_comprehensive_integration(
        self,
        federated_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Task 2(c): Main integration function
        Demonstrates comprehensive LLM + SQL results integration
        """
        print("\n" + "="*80)
        print("TASK 2(c): LLM + SQL RESULTS INTEGRATION")
        print("="*80)

        moviedb_data = federated_results.get("moviedb_results", {}).get("data", [])
        musicdb_data = federated_results.get("musicdb_results", {}).get("data", [])
        mongodb_data = federated_results.get("mongodb_results", {}).get("data", [])

        integrated_results = []

        for movie in moviedb_data:
            print(f"\n[Integrating] {movie.get('movie_title')}...")

            # Step 1: Enrich movie with LLM insights
            enriched_movie = self.integrate_movie_with_llm_enrichment(movie)

            # Step 2: Match and analyze songs with LLM
            movie_songs = [s for s in musicdb_data if s.get("movie_title") == movie.get("movie_title")]
            songs_with_analysis = self.integrate_songs_with_llm_analysis(
                movie.get("movie_title"),
                movie_songs
            )

            # Step 3: Match streaming data with LLM fuzzy matching
            movie_streaming = next(
                (m for m in mongodb_data if m.get("title") == movie.get("movie_title")),
                None
            )

            # Step 4: Cross-database integration with LLM
            comprehensive_result = self.integrate_cross_database_results(
                enriched_movie,
                musicdb_data,
                movie_streaming or {}
            )

            integrated_results.append(comprehensive_result)

        # Generate integration report
        report = {
            "total_movies_integrated": len(integrated_results),
            "integration_logs": self.integration_logs,
            "integrated_results": integrated_results,
            "methodology": {
                "step_1": "Federated SQL queries to MovieDB and MusicDB",
                "step_2": "NoSQL query to MongoDB",
                "step_3": "LLM enrichment of SQL results",
                "step_4": "LLM fuzzy matching across databases",
                "step_5": "LLM summary generation"
            }
        }

        print(f"\n{'='*80}")
        print(f"Integration Complete!")
        print(f"Total Entities Integrated: {len(integrated_results)}")
        print(f"Total LLM Operations: {len(self.integration_logs)}")
        print(f"{'='*80}\n")

        return report


def demonstrate_results_integration():
    """
    Demonstrates results integration for submission
    """
    print("\n" + "="*80)
    print("TASK 2(c): RESULTS INTEGRATION DEMONSTRATION")
    print("="*80)

    integrator = ResultsIntegrator()

    # Example movie data from SQL
    movie_data = {
        "movie_title": "3 Idiots",
        "release_year": 2009,
        "director": "Rajkumar Hirani",
        "genre": "Comedy-Drama",
        "actors": ["Aamir Khan", "Kareena Kapoor", "R. Madhavan"]
    }

    # Example songs data from SQL
    songs_data = [
        {"song_title": "All Is Well", "singer": "Shaan", "composer": "Shantanu Moitra"},
        {"song_title": "Zoobi Doobi", "singer": "Shreya Ghoshal", "composer": "Shantanu Moitra"}
    ]

    # Example MongoDB data
    streaming_data = {
        "title": "3 Idiots",
        "watch_links": ["Netflix", "Amazon Prime"]
    }

    print("\n[1] Enriching Movie Data with LLM...")
    enriched = integrator.integrate_movie_with_llm_enrichment(movie_data)
    print(f"✓ Added LLM enrichment: {list(enriched.get('llm_enrichment', {}).keys())}")

    print("\n[2] Analyzing Songs with LLM...")
    songs_analysis = integrator.integrate_songs_with_llm_analysis("3 Idiots", songs_data)
    print(f"✓ Generated music analysis with {len(songs_data)} songs")

    print("\n[3] Cross-Database Integration with LLM Fuzzy Matching...")
    integrated = integrator.integrate_cross_database_results(
        movie_data,
        songs_data,
        streaming_data
    )
    print(f"✓ Integrated data from 3 sources")
    print(f"✓ Songs matched: {len(integrated['associated_songs'])}")
    print(f"✓ Streaming info: {bool(integrated['streaming_info'])}")

    print("\n" + "="*80)
    print("INTEGRATION SUMMARY")
    print("="*80)
    print(f"Total LLM Operations: {len(integrator.integration_logs)}")
    print("\nIntegration Log:")
    for log in integrator.integration_logs:
        print(f"  • {log['movie']}: {log['integration_type']} - {log['status']}")


if __name__ == "__main__":
    demonstrate_results_integration()

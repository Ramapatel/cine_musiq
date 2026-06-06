from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from fuzzywuzzy import process, fuzz
import mysql.connector
import pymongo
import json
from llm_utils import llm_parse_query, llm_verify_title_match, gemini_fallback_answer, gemini_chat_answer
from fuzzy_matcher import FuzzyMatcher
from dotenv import load_dotenv
import os

# ----------------------------------------------------
# Load environment variables
# ----------------------------------------------------
load_dotenv()

# ----------------------------------------------------
# Initialize FastAPI app
# ----------------------------------------------------
app = FastAPI(
    title="🎬 CineMusiq – Federated Movie + Music Query System",
    description="An intelligent, cross-database query system integrating MovieDB, MusicDB, and MongoDB.",
    version="1.2.0",
)

# ----------------------------------------------------
# Template Configuration
# ----------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=BASE_DIR)
app.mount("/static", StaticFiles(directory=BASE_DIR), name="static")

# ----------------------------------------------------
# Database Configurations
# ----------------------------------------------------
MOVIEDB_CONFIG = {
    "host": os.getenv("MOVIEDB_HOST"),
    "user": os.getenv("MOVIEDB_USER"),
    "password": os.getenv("MOVIEDB_PASS"),
    "database": os.getenv("MOVIEDB_NAME"),
}

MUSICDB_CONFIG = {
    "host": os.getenv("MUSICDB_HOST"),
    "user": os.getenv("MUSICDB_USER"),
    "password": os.getenv("MUSICDB_PASS"),
    "database": os.getenv("MUSICDB_NAME"),
}

# ----------------------------------------------------
# MongoDB Configuration
# ----------------------------------------------------
MONGO_URI = os.getenv("MONGO_URI")
mongo_client = pymongo.MongoClient(MONGO_URI)
mongo_db = mongo_client[os.getenv("MONGO_DB_NAME")]
mongo_movies = mongo_db[os.getenv("MONGO_COLLECTION")]

# ----------------------------------------------------
# Pydantic Request Model
# ----------------------------------------------------
class QueryRequest(BaseModel):
    q: str


# ----------------------------------------------------
# Routes
# ----------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    """Serve the main CineMusiq web interface"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health_check():
    """Basic server health check"""
    return {"status": " OK", "llm_model": "Gemini 2.5 Flash"}


# ----------------------------------------------------
# Helper: Filter Response Based on User Intent
# ----------------------------------------------------
def filter_response_by_intent(data, parsed_query):
    """
    Filters the response data based on include_* flags from LLM parsing.
    Only returns what the user explicitly requested.
    """
    # Extract all include flags
    include_biography = parsed_query.get("include_biography")
    include_movies = parsed_query.get("include_movies")
    include_songs = parsed_query.get("include_songs")
    include_awards = parsed_query.get("include_awards")
    include_description = parsed_query.get("include_description")
    include_short_description = parsed_query.get("include_short_description")
    include_long_description = parsed_query.get("include_long_description")
    include_rating = parsed_query.get("include_rating")
    include_role = parsed_query.get("include_role")
    include_genre = parsed_query.get("include_genre")
    include_release_year = parsed_query.get("include_release_year")
    include_cast = parsed_query.get("include_cast")
    include_director = parsed_query.get("include_director")

    # If fetch_all intent and no flags specified, return everything
    intent = parsed_query.get("intent", "").lower()
    has_any_flag = any([
        include_biography, include_movies, include_songs, include_awards,
        include_description, include_short_description, include_long_description,
        include_rating, include_role, include_genre, include_release_year,
        include_cast, include_director
    ])

    if intent == "fetch_all" and not has_any_flag:
        return data  # Return everything for fetch_all with no specific flags

    # If no flags at all, return everything
    if not has_any_flag:
        return data

    # Filter results based on flags
    if "CineMusiqResult" in data and isinstance(data["CineMusiqResult"], list):
        filtered_results = []
        for item in data["CineMusiqResult"]:
            filtered_item = {}

            # Always include basic identifiers
            for key in ["movie_title", "actor_name", "person_name", "song_title"]:
                if key in item:
                    filtered_item[key] = item[key]

            # Include fields based on flags
            if include_biography:
                for key in ["biography", "bio", "date_of_birth", "place_of_birth", "full_name"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_movies:
                for key in ["movies", "movies_by_genre", "total_movies"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_songs:
                for key in ["songs", "song_title", "singer", "composer"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_awards:
                for key in ["awards", "award_count", "award_name", "award_category", "year_won"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_description or include_short_description:
                for key in ["description", "short_description"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_long_description:
                if "long_description" in item:
                    filtered_item["long_description"] = item["long_description"]

            if include_rating:
                for key in ["rating", "reviews"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_role:
                if "role" in item:
                    filtered_item["role"] = item["role"]

            if include_genre:
                for key in ["genre", "genres"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_release_year:
                if "release_year" in item:
                    filtered_item["release_year"] = item["release_year"]

            if include_cast:
                for key in ["cast", "actors"]:
                    if key in item:
                        filtered_item[key] = item[key]

            if include_director:
                if "director" in item:
                    filtered_item["director"] = item["director"]

            filtered_results.append(filtered_item)

        data["CineMusiqResult"] = filtered_results

    return data

# ----------------------------------------------------
# Main Federated Query Endpoint
# ----------------------------------------------------
@app.post("/query", response_model=dict, tags=["Federated Query"], summary="Ask CineMusiq Query System")
async def query_api(request_data: QueryRequest):
    try:
        query_text = request_data.q
        results = {}
        fuzzy_corrections = {}

        # Step 1: Parse query with Gemini LLM
        parsed_query = llm_parse_query(query_text)

        # DEBUG: Print parsed query
        print(f"\n{'='*60}")
        print(f"🔍 USER QUERY: {query_text}")
        print(f"{'='*60}")
        print(f"📋 PARSED RESULT:")
        import json
        print(json.dumps(parsed_query, indent=2))
        print(f"{'='*60}\n")

        actor_name = parsed_query.get("actor_name")
        release_year = parsed_query.get("release_year")
        year_from = parsed_query.get("year_from")
        year_to = parsed_query.get("year_to")
        movie_title = parsed_query.get("movie_title")
        song_title = parsed_query.get("song_title")
        award_category = parsed_query.get("award_category")
        award_name = parsed_query.get("award_name")
        award_year = parsed_query.get("award_year")
        person_type = parsed_query.get("person_type")
        user_intent = (parsed_query.get("intent") or "").lower()

        # Step 1.5: Apply fuzzy matching to handle spelling mistakes
        fuzzy_matcher = FuzzyMatcher()

        # Fuzzy match actor name if provided
        if actor_name:
            actor_match = fuzzy_matcher.fuzzy_match_actor(actor_name)

            if actor_match.get("needs_confirmation") and actor_match.get("suggestions"):
                # Multiple similar actors found, ask user to clarify
                return JSONResponse(content={
                    "parsed": parsed_query,
                    "fuzzy_match_needed": True,
                    "match_type": "actor",
                    "original_query": actor_name,
                    "message": actor_match.get("message"),
                    "suggestions": [
                        {"name": s[0] if isinstance(s, tuple) else s,
                         "confidence": s[1] if isinstance(s, tuple) else 100}
                        for s in actor_match["suggestions"][:5]
                    ],
                    "hint": "Please refine your query with the exact actor name from suggestions above."
                })

            # Auto-correct if good match found
            if not actor_match.get("exact_match") and actor_match.get("best_match"):
                fuzzy_corrections["actor_name"] = {
                    "original": actor_name,
                    "corrected": actor_match["best_match"],
                    "confidence": actor_match["confidence"],
                    "message": actor_match.get("message")
                }
                actor_name = actor_match["best_match"]
                parsed_query["actor_name"] = actor_name

        # Fuzzy match movie title if provided
        if movie_title:
            movie_match = fuzzy_matcher.fuzzy_match_movie(movie_title)

            if movie_match.get("needs_confirmation") and movie_match.get("suggestions"):
                # Multiple similar movies found, ask user to clarify
                return JSONResponse(content={
                    "parsed": parsed_query,
                    "fuzzy_match_needed": True,
                    "match_type": "movie",
                    "original_query": movie_title,
                    "message": movie_match.get("message"),
                    "suggestions": [
                        {"name": s[0] if isinstance(s, tuple) else s,
                         "confidence": s[1] if isinstance(s, tuple) else 100}
                        for s in movie_match["suggestions"][:5]
                    ],
                    "hint": "Please refine your query with the exact movie title from suggestions above."
                })

            # Auto-correct if good match found
            if not movie_match.get("exact_match") and movie_match.get("best_match"):
                fuzzy_corrections["movie_title"] = {
                    "original": movie_title,
                    "corrected": movie_match["best_match"],
                    "confidence": movie_match["confidence"],
                    "message": movie_match.get("message")
                }
                movie_title = movie_match["best_match"]
                parsed_query["movie_title"] = movie_title

        # ----------------------------------------------------
        # Step 1.7: Handle Song-Based Queries (Reverse Lookup with Fuzzy Matching)
        # ----------------------------------------------------
        if song_title and not movie_title:
            # Apply fuzzy matching to song title
            song_match = fuzzy_matcher.fuzzy_match_song(song_title)

            if song_match.get("needs_confirmation") and song_match.get("suggestions"):
                # Multiple similar songs found, ask user to clarify
                return JSONResponse(content={
                    "parsed": parsed_query,
                    "fuzzy_match_needed": True,
                    "match_type": "song",
                    "original_query": song_title,
                    "message": song_match.get("message"),
                    "suggestions": [
                        {"name": s[0] if isinstance(s, tuple) else s,
                         "confidence": s[1] if isinstance(s, tuple) else 100}
                        for s in song_match["suggestions"][:5]
                    ],
                    "hint": "Please refine your query with the exact song name from suggestions above."
                })

            # Auto-correct if good match found
            if not song_match.get("exact_match") and song_match.get("best_match"):
                fuzzy_corrections["song_title"] = {
                    "original": song_title,
                    "corrected": song_match["best_match"],
                    "confidence": song_match["confidence"],
                    "message": song_match.get("message")
                }
                song_title = song_match["best_match"]
                parsed_query["song_title"] = song_title

            # User asked for a song - find which movie it belongs to
            try:
                conn_song = mysql.connector.connect(**MUSICDB_CONFIG)
                cur_song = conn_song.cursor(dictionary=True)
                cur_song.execute("""
                    SELECT movie_title, song_title, singer, composer, lyricist
                    FROM songs
                    WHERE song_title = %s
                    LIMIT 1
                """, (song_title,))
                song_info = cur_song.fetchone()
                cur_song.close()
                conn_song.close()

                if song_info:
                    # Found the song! Now use the movie_title to fetch full details
                    movie_title = song_info["movie_title"]
                    parsed_query["movie_title"] = movie_title
                    print(f"Song '{song_title}' found in movie: {movie_title}")
                else:
                    # Song not found in database
                    return JSONResponse(content={
                        "parsed": parsed_query,
                        "error": f"Song '{song_title}' not found in database",
                        "CineMusiqResult": []
                    })
            except Exception as e:
                print(f"ERROR fetching song info: {e}")

        # ----------------------------------------------------
        # Step 1.8: Handle Award Provider Queries
        # ----------------------------------------------------
        if user_intent == "fetch_award_providers":
            try:
                conn = mysql.connector.connect(**MUSICDB_CONFIG)
                cur = conn.cursor(dictionary=True)

                # Get all unique award providers
                cur.execute("SELECT DISTINCT award_name FROM singer_awards WHERE award_name IS NOT NULL ORDER BY award_name")
                award_providers = cur.fetchall()

                cur.close()
                conn.close()

                providers_list = [p["award_name"] for p in award_providers]

                return JSONResponse(content={
                    "parsed": parsed_query,
                    "award_providers": providers_list,
                    "total_providers": len(providers_list),
                    "message": f"Found {len(providers_list)} award providers in the database"
                })
            except Exception as e:
                return JSONResponse(content={
                    "parsed": parsed_query,
                    "error": f"Error fetching award providers: {str(e)}",
                    "award_providers": []
                })

        # ----------------------------------------------------
        # Step 1.65: Handle Multi-Genre Actor Queries
        # ----------------------------------------------------
        if user_intent == "fetch_actors_multi_genre":
            try:
                genres = parsed_query.get("genres", [])
                include_bio = parsed_query.get("include_biography", False)
                include_movies = parsed_query.get("include_movies", False)

                if not genres or len(genres) < 2:
                    return JSONResponse(content={
                        "parsed": parsed_query,
                        "error": "Please specify at least 2 genres to search for multi-genre actors",
                        "CineMusiqResult": []
                    })

                conn = mysql.connector.connect(**MOVIEDB_CONFIG)
                cur = conn.cursor(dictionary=True)

                # Find actors who worked in ALL specified genres
                placeholders = ', '.join(['%s'] * len(genres))
                genre_count = len(genres)

                query = f"""
                    SELECT
                        a.actor_id,
                        a.name AS actor_name,
                        a.bio,
                        a.date_of_birth,
                        a.place_of_birth,
                        GROUP_CONCAT(DISTINCT mg.genre ORDER BY mg.genre) AS all_genres,
                        GROUP_CONCAT(DISTINCT m.title ORDER BY m.release_year DESC SEPARATOR '|||') AS all_movies,
                        GROUP_CONCAT(DISTINCT CONCAT(m.title, ':', mg.genre) ORDER BY m.release_year DESC SEPARATOR '|||') AS movies_with_genres
                    FROM artists a
                    JOIN movie_cast mc ON a.actor_id = mc.actor_id
                    JOIN movies m ON mc.movie_id = m.movie_id
                    JOIN movie_genres mg ON m.movie_id = mg.movie_id
                    WHERE mg.genre IN ({placeholders})
                    GROUP BY a.actor_id, a.name, a.bio, a.date_of_birth, a.place_of_birth
                    HAVING COUNT(DISTINCT mg.genre) >= %s
                    ORDER BY a.name
                """

                cur.execute(query, tuple(genres) + (genre_count,))
                actors = cur.fetchall()
                cur.close()
                conn.close()

                # Process results to organize by genre
                result = []
                for actor in actors:
                    actor_result = {
                        "actor_id": actor['actor_id'],
                        "actor_name": actor['actor_name'],
                        "genres_worked_in": genres
                    }

                    # Only include movies if user requested them
                    if include_movies:
                        movies_with_genres = actor['movies_with_genres'].split('|||') if actor['movies_with_genres'] else []

                        # Organize movies by genre (case-insensitive matching)
                        genre_movies = {genre: [] for genre in genres}
                        for movie_genre in movies_with_genres:
                            if ':' in movie_genre:
                                movie, genre = movie_genre.split(':', 1)
                                # Match genre case-insensitively
                                for search_genre in genres:
                                    if genre.lower() == search_genre.lower():
                                        if movie not in genre_movies[search_genre]:
                                            genre_movies[search_genre].append(movie)
                                        break

                        actor_result["movies_by_genre"] = genre_movies
                        actor_result["total_movies"] = len(set(actor['all_movies'].split('|||') if actor['all_movies'] else []))

                    # Include biography if requested
                    if include_bio and actor['bio']:
                        actor_result["biography"] = actor['bio']
                        actor_result["date_of_birth"] = str(actor['date_of_birth']) if actor['date_of_birth'] else None
                        actor_result["place_of_birth"] = actor['place_of_birth']

                    result.append(actor_result)

                return JSONResponse(content={
                    "parsed": parsed_query,
                    "corrected_query": parsed_query.get("corrected_query"),
                    "CineMusiqResult": result,
                    "total_actors_found": len(result),
                    "genres_searched": genres,
                    "message": f"Found {len(result)} actors who worked in all {len(genres)} genres: {', '.join(genres)}"
                })

            except Exception as e:
                print(f"ERROR in multi-genre query: {e}")
                import traceback
                traceback.print_exc()
                return JSONResponse(content={
                    "parsed": parsed_query,
                    "error": f"Error processing multi-genre query: {str(e)}",
                    "CineMusiqResult": []
                })

        # ----------------------------------------------------
        # Step 1.75: Fetch Actor Bio (if searching by actor)
        # ----------------------------------------------------
        actor_info = None
        if actor_name:
            try:
                conn_actor = mysql.connector.connect(**MOVIEDB_CONFIG)
                cur_actor = conn_actor.cursor(dictionary=True)
                cur_actor.execute("""
                    SELECT actor_id, name, date_of_birth, place_of_birth, gender, role, bio
                    FROM artists
                    WHERE name LIKE %s
                    LIMIT 1
                """, (f"%{actor_name}%",))
                actor_info = cur_actor.fetchone()
                cur_actor.close()
                conn_actor.close()
            except Exception as e:
                print(f"ERROR fetching actor info: {e}")

        # ----------------------------------------------------
        # Step 1.9: Handle Pure Award Queries (no movie/actor context)
        # ----------------------------------------------------
        # If user is ONLY asking about awards (not tied to specific movies/actors)
        # Examples: "best actor award 2025", "filmfare awards 2022", "director awards 2024"
        print(f"\n🔍 AWARD QUERY CHECK:")
        print(f"   user_intent = '{user_intent}'")
        print(f"   actor_name = {actor_name}")
        print(f"   movie_title = {movie_title}")
        print(f"   Condition met: {user_intent == 'fetch_awards' and not actor_name and not movie_title}\n")

        if user_intent == "fetch_awards" and not actor_name and not movie_title:
            try:
                conn = mysql.connector.connect(**MUSICDB_CONFIG)
                cur = conn.cursor(dictionary=True)

                # Fetch all awards and apply filters
                awards_sql = """
                    SELECT singer_name, award_name, category, song_title, movie_title, year_won
                    FROM singer_awards
                """
                cur.execute(awards_sql)
                all_awards = cur.fetchall()

                filtered_awards = []
                directors_found = set()  # For director queries

                for award in all_awards:
                    award_category_db = award["category"] or ""
                    award_name_db = award["award_name"] or ""
                    award_year_db = award["year_won"]
                    award_singer = award["singer_name"]

                    # Filter by year
                    if award_year and award_year_db != award_year:
                        continue

                    # Filter by award name (fuzzy)
                    if award_name:
                        if not (award_name.lower() in award_name_db.lower() or
                                award_name_db.lower() in award_name.lower() or
                                fuzz.partial_ratio(award_name.lower(), award_name_db.lower()) >= 75):
                            continue

                    # Filter by award category (fuzzy)
                    if award_category:
                        if not (award_category.lower() in award_category_db.lower() or
                                award_category_db.lower() in award_category.lower() or
                                fuzz.partial_ratio(award_category.lower(), award_category_db.lower()) >= 70):
                            continue

                    # Filter by person type based on category
                    if person_type == "actor":
                        # Only include awards with "actor" or "actress" in category
                        if not ("actor" in award_category_db.lower() or "actress" in award_category_db.lower()):
                            continue
                    elif person_type == "director":
                        # Only include awards with "director" in category
                        if not ("director" in award_category_db.lower()):
                            continue
                        if award_singer:
                            directors_found.add(award_singer)
                    elif person_type == "singer":
                        # Only include awards with "singer", "playback", "music" in category
                        if not ("singer" in award_category_db.lower() or
                                "playback" in award_category_db.lower() or
                                "music" in award_category_db.lower() or
                                "vocal" in award_category_db.lower()):
                            continue

                    filtered_awards.append(award)

                cur.close()
                conn.close()

                # Check if user wants biography and/or filtering by multiple awards
                include_bio = parsed_query.get("include_biography", False)
                min_award_count = parsed_query.get("min_award_count", 1)

                # Group awards by person to get counts
                person_awards = {}
                for award in filtered_awards:
                    person_name = award["singer_name"]
                    if person_name:
                        if person_name not in person_awards:
                            person_awards[person_name] = []
                        person_awards[person_name].append(award)

                # If biography is requested OR if person_type is specified OR min_award_count > 1, return grouped by person
                if include_bio or person_type or min_award_count > 1:
                    person_results = []

                    for person_name, awards in person_awards.items():
                        # Filter by minimum award count
                        if len(awards) < min_award_count:
                            continue
                        person_entry = {
                            "person_name": person_name,
                            "award_count": len(awards),
                            "awards": [{
                                "award_name": a["award_name"],
                                "category": a["category"],
                                "year_won": a["year_won"],
                                "movie_title": a["movie_title"],
                                "song_title": a["song_title"]
                            } for a in awards]
                        }

                        # Fetch biography if requested and person_type is actor
                        if include_bio and person_type == "actor":
                            try:
                                conn_actor = mysql.connector.connect(**MOVIEDB_CONFIG)
                                cur_actor = conn_actor.cursor(dictionary=True)

                                # Search for actor by name
                                cur_actor.execute("""
                                    SELECT name, bio, date_of_birth, place_of_birth
                                    FROM artists
                                    WHERE LOWER(name) LIKE %s
                                    LIMIT 1
                                """, (f"%{person_name.lower()}%",))

                                actor_info = cur_actor.fetchone()
                                cur_actor.close()
                                conn_actor.close()

                                if actor_info:
                                    person_entry["biography"] = actor_info.get("bio")
                                    person_entry["date_of_birth"] = str(actor_info.get("date_of_birth")) if actor_info.get("date_of_birth") else None
                                    person_entry["place_of_birth"] = actor_info.get("place_of_birth")
                                    person_entry["full_name"] = actor_info.get("name")
                            except Exception as e:
                                print(f"Error fetching bio for {person_name}: {e}")

                        person_results.append(person_entry)

                    # Sort by award count descending
                    person_results.sort(key=lambda x: x["award_count"], reverse=True)

                    response_data = {
                        "parsed": parsed_query,
                        "CineMusiqResult": person_results,
                        "total_people": len(person_results),
                        "total_awards": len(filtered_awards),
                        "message": f"Found {len(person_results)} {person_type or 'people'} with {len(filtered_awards)} total awards"
                    }

                    return JSONResponse(content=response_data)

                # Check if user wants movie descriptions
                include_description = parsed_query.get("include_description", False)
                include_short_description = parsed_query.get("include_short_description", False)
                include_long_description = parsed_query.get("include_long_description", False)

                # If user asks for descriptions, group by movie and fetch descriptions
                if include_description or include_short_description or include_long_description:
                    print(f"\n=== MOVIE DESCRIPTION QUERY ===")
                    print(f"Total awards found: {len(filtered_awards)}")

                    # Filter awards to get movies that have awards
                    # Include actor/director awards if they have a movie_title
                    # Exclude only pure singer/music awards
                    movie_awards = []
                    for award in filtered_awards:
                        movie_title = award["movie_title"]
                        category = award["category"] or ""

                        # Include if:
                        # 1. Has a movie title
                        # 2. Is NOT a pure singer/music award (those are for songs, not movies)
                        # Include actor/director awards since they're tied to movies
                        is_singer_award = any(keyword in category.lower() for keyword in ["playback singer", "music director", "best music", "vocal"])

                        if movie_title and not is_singer_award:
                            movie_awards.append(award)
                            print(f"✓ Including: {movie_title} - {category}")
                        else:
                            if not movie_title:
                                print(f"✗ Skipped (no movie): {category} - {award.get('singer_name')}")
                            elif is_singer_award:
                                print(f"✗ Skipped (music award): {movie_title} - {category}")
                            else:
                                print(f"✗ Skipped (other): {movie_title} - {category}")

                    print(f"\nMovie awards after filtering: {len(movie_awards)}")

                    # Check if we have any movie awards
                    if not movie_awards:
                        print("⚠️ No movie awards found in database - using Gemini fallback")

                        # Use Gemini to generate an answer based on general knowledge
                        try:
                            fallback_response = gemini_fallback_answer(
                                query=query_text,
                                context={
                                    "searched_for": "Movies with awards and their descriptions",
                                    "reason": "Database contains singer/music awards but no movie awards were found",
                                    "partial_results": f"Found {len(filtered_awards)} total awards, but none were for movies (all were music/singer awards)"
                                }
                            )

                            print(f"✓ Gemini fallback successful!")
                            print(f"Answer preview: {fallback_response.get('answer', '')[:100]}...")

                            return JSONResponse(content={
                                "parsed": parsed_query,
                                "CineMusiqResult": [],
                                "gemini_answer": fallback_response.get("answer"),
                                "source": fallback_response.get("source"),
                                "confidence": fallback_response.get("confidence"),
                                "message": "No movie awards found in database. Showing answer from AI knowledge base instead.",
                                "total_movies": 0,
                                "total_awards": 0,
                                "is_fallback": True
                            })
                        except Exception as e:
                            print(f"✗ Gemini fallback failed: {e}")
                            import traceback
                            traceback.print_exc()

                            return JSONResponse(content={
                                "parsed": parsed_query,
                                "CineMusiqResult": [],
                                "message": f"No movie awards found in database and fallback failed: {str(e)}",
                                "total_movies": 0,
                                "total_awards": 0,
                                "error": str(e)
                            })

                    # Group awards by movie
                    movies_with_awards_dict = {}
                    for award in movie_awards:
                        movie_title = award["movie_title"]
                        if movie_title not in movies_with_awards_dict:
                            movies_with_awards_dict[movie_title] = []
                        movies_with_awards_dict[movie_title].append(award)

                    # Fetch movie descriptions from MongoDB with fuzzy matching
                    print(f"\n=== Fetching descriptions for {len(movies_with_awards_dict)} movies ===")

                    # Get all movie titles from MongoDB for fuzzy matching
                    all_mongo_movies = list(mongo_movies.find({}, {"title": 1, "short_description": 1, "long_description": 1, "_id": 0}))
                    mongo_titles = [m["title"] for m in all_mongo_movies]

                    # Helper function to normalize movie titles
                    def normalize_title(title):
                        """Normalize title by removing special chars, extra spaces, common words"""
                        import re
                        if not title:
                            return ""
                        # Convert to lowercase
                        normalized = title.lower()
                        # Remove special characters but keep spaces
                        normalized = re.sub(r'[^\w\s]', ' ', normalized)
                        # Remove extra spaces
                        normalized = ' '.join(normalized.split())
                        return normalized

                    movie_results = []
                    for movie_title, awards in movies_with_awards_dict.items():
                        movie_entry = {
                            "movie_title": movie_title,
                            "award_count": len(awards),
                            "awards": [{
                                "award_name": a["award_name"],
                                "category": a["category"],
                                "year_won": a["year_won"],
                                "winner": a["singer_name"]
                            } for a in awards]
                        }

                        # Fetch description from MongoDB with fuzzy matching
                        try:
                            mongo_movie = None
                            matched_title = None

                            # Normalize the search title
                            normalized_search = normalize_title(movie_title)

                            # Try exact match first (case-insensitive)
                            for mongo_title in mongo_titles:
                                if mongo_title.lower() == movie_title.lower():
                                    matched_title = mongo_title
                                    print(f"✓ Exact match: '{movie_title}' = '{matched_title}'")
                                    break

                            # If exact match fails, try normalized match
                            if not matched_title:
                                for mongo_title in mongo_titles:
                                    if normalize_title(mongo_title) == normalized_search:
                                        matched_title = mongo_title
                                        print(f"✓ Normalized match: '{movie_title}' → '{matched_title}'")
                                        break

                            # If still no match, try fuzzy matching
                            if not matched_title:
                                from fuzzywuzzy import fuzz
                                best_ratio = 0
                                best_match = None
                                best_strategy = ""

                                for mongo_title in mongo_titles:
                                    # Try multiple fuzzy matching strategies
                                    ratio1 = fuzz.ratio(movie_title.lower(), mongo_title.lower())
                                    ratio2 = fuzz.partial_ratio(movie_title.lower(), mongo_title.lower())
                                    ratio3 = fuzz.token_sort_ratio(movie_title.lower(), mongo_title.lower())

                                    # Also try with normalized titles
                                    ratio4 = fuzz.ratio(normalized_search, normalize_title(mongo_title))
                                    ratio5 = fuzz.token_set_ratio(movie_title.lower(), mongo_title.lower())

                                    max_ratio = max(ratio1, ratio2, ratio3, ratio4, ratio5)

                                    # Track which strategy worked best
                                    if max_ratio == ratio1:
                                        strategy = "simple"
                                    elif max_ratio == ratio2:
                                        strategy = "partial"
                                    elif max_ratio == ratio3:
                                        strategy = "token_sort"
                                    elif max_ratio == ratio4:
                                        strategy = "normalized"
                                    else:
                                        strategy = "token_set"

                                    # Lower threshold to 80% to catch more matches
                                    if max_ratio >= 80 and max_ratio > best_ratio:
                                        best_ratio = max_ratio
                                        best_match = mongo_title
                                        best_strategy = strategy

                                if best_match:
                                    matched_title = best_match
                                    print(f"🔍 Fuzzy match ({best_strategy}): '{movie_title}' → '{matched_title}' (confidence: {best_ratio}%)")

                            # Fetch the matched movie from MongoDB
                            if matched_title:
                                mongo_movie = next((m for m in all_mongo_movies if m["title"] == matched_title), None)

                            if mongo_movie:
                                # Fetch descriptions
                                if include_short_description or include_description:
                                    short_desc = mongo_movie.get("short_description")
                                    if short_desc:
                                        movie_entry["short_description"] = short_desc
                                    else:
                                        print(f"⚠️ No short_description field for: {movie_title}")
                                        movie_entry["short_description"] = "Short description not available in database"

                                if include_long_description or include_description:
                                    long_desc = mongo_movie.get("long_description")
                                    if long_desc:
                                        movie_entry["long_description"] = long_desc
                                    else:
                                        print(f"⚠️ No long_description field for: {movie_title}")

                                print(f"✓ Found MongoDB entry for: {movie_title}")
                            else:
                                print(f"✗ No MongoDB match found for: {movie_title}")
                                print(f"   Trying Gemini fallback for movie description...")

                                # Try to get description from Gemini
                                try:
                                    fallback_desc = gemini_fallback_answer(
                                        query=f"short description of Bollywood movie {movie_title}",
                                        context={
                                            "searched_for": f"Description for movie '{movie_title}'",
                                            "reason": "Movie not found in MongoDB",
                                            "partial_results": f"Movie won {len(awards)} award(s)"
                                        }
                                    )

                                    if include_short_description or include_description:
                                        movie_entry["short_description"] = fallback_desc.get("answer", "Description not available")
                                        movie_entry["description_source"] = "gemini_knowledge"
                                    if include_long_description or include_description:
                                        movie_entry["long_description"] = fallback_desc.get("answer", "Long description not available")
                                        movie_entry["description_source"] = "gemini_knowledge"

                                    print(f"✓ Got description from Gemini for: {movie_title}")
                                except Exception as e:
                                    print(f"✗ Gemini fallback also failed for {movie_title}: {e}")
                                    if include_short_description or include_description:
                                        movie_entry["short_description"] = f"Movie '{movie_title}' won awards but description not available."
                                    if include_long_description or include_description:
                                        movie_entry["long_description"] = f"Long description not available for '{movie_title}'"

                        except Exception as e:
                            print(f"✗ Error fetching description for {movie_title}: {e}")
                            import traceback
                            traceback.print_exc()
                            if include_short_description or include_description:
                                movie_entry["short_description"] = f"Error fetching description: {str(e)}"
                            if include_long_description:
                                movie_entry["long_description"] = f"Error fetching long description: {str(e)}"

                        movie_results.append(movie_entry)

                    # Sort by award count descending
                    movie_results.sort(key=lambda x: x["award_count"], reverse=True)

                    response_data = {
                        "parsed": parsed_query,
                        "CineMusiqResult": movie_results,
                        "total_movies": len(movie_results),
                        "total_awards": len(movie_awards),
                        "message": f"Found {len(movie_results)} movies with {len(movie_awards)} awards (Best Actor, Best Director, etc. - excluding music/singer awards)"
                    }

                    return JSONResponse(content=response_data)

                # Original behavior: return individual awards
                award_results = []
                movies_with_awards = set()

                for award in filtered_awards:
                    award_results.append({
                        "award_winner": award["singer_name"],
                        "award_name": award["award_name"],
                        "award_category": award["category"],
                        "song_title": award["song_title"],
                        "movie_title": award["movie_title"],
                        "year_won": award["year_won"]
                    })
                    if award["movie_title"]:
                        movies_with_awards.add(award["movie_title"])

                response_data = {
                    "parsed": parsed_query,
                    "CineMusiqResult": award_results,
                    "awards": filtered_awards,
                    "total_awards": len(filtered_awards),
                    "movies_with_awards": sorted(list(movies_with_awards)),
                    "total_movies": len(movies_with_awards)
                }

                # For director queries, also return unique director names
                if person_type == "director":
                    response_data["directors"] = sorted(list(directors_found))
                    response_data["total_directors"] = len(directors_found)
                    response_data["message"] = f"Found {len(filtered_awards)} awards won by {len(directors_found)} directors in {len(movies_with_awards)} movies"
                else:
                    response_data["message"] = f"Found {len(filtered_awards)} awards in {len(movies_with_awards)} movies matching your query"

                return JSONResponse(content=response_data)

            except Exception as e:
                return JSONResponse(content={
                    "parsed": parsed_query,
                    "error": f"Error fetching awards: {str(e)}",
                    "awards": []
                })

        # ----------------------------------------------------
        # Step 2: Query MovieDB (fetch movie info + all actors + roles)
        # ----------------------------------------------------
        movies_list = []
        try:
            conn = mysql.connector.connect(**MOVIEDB_CONFIG)
            cur = conn.cursor(dictionary=True)

            # Case 1: Search by movie title
            if movie_title:
                sql = """
                    SELECT
                        m.title AS movie_title,
                        m.release_year,
                        m.director,
                        g.genre,
                        l.city,
                        l.state,
                        a.name AS actor_name,
                        c.role_type,
                        c.character_name
                    FROM movies m
                    LEFT JOIN movie_cast c ON m.movie_id = c.movie_id
                    LEFT JOIN artists a ON c.actor_id = a.actor_id
                    LEFT JOIN movie_genres g ON m.movie_id = g.movie_id
                    LEFT JOIN movie_shooting_locations l ON m.movie_id = l.movie_id
                    WHERE m.title LIKE %s
                """
                params = [f"%{movie_title}%"]

                # Add year filtering
                if year_from and year_to:
                    sql += " AND m.release_year >= %s AND m.release_year <= %s"
                    params.extend([year_from, year_to])
                elif release_year:
                    sql += " AND m.release_year = %s"
                    params.append(release_year)

                cur.execute(sql, tuple(params))

            # Case 2: Search by actor name
            elif actor_name:
                # Use subquery to get ALL actors from movies featuring the searched actor
                sql = """
                    SELECT
                        m.title AS movie_title,
                        m.release_year,
                        m.director,
                        g.genre,
                        l.city,
                        l.state,
                        a.name AS actor_name,
                        c.role_type,
                        c.character_name
                    FROM movies m
                    LEFT JOIN movie_cast c ON m.movie_id = c.movie_id
                    LEFT JOIN artists a ON c.actor_id = a.actor_id
                    LEFT JOIN movie_genres g ON m.movie_id = g.movie_id
                    LEFT JOIN movie_shooting_locations l ON m.movie_id = l.movie_id
                    WHERE m.movie_id IN (
                        SELECT DISTINCT m2.movie_id
                        FROM movies m2
                        JOIN movie_cast c2 ON m2.movie_id = c2.movie_id
                        JOIN artists a2 ON c2.actor_id = a2.actor_id
                        WHERE a2.name LIKE %s
                """
                params = [f"%{actor_name}%"]

                # Add year filtering to subquery
                if year_from and year_to:
                    sql += " AND m2.release_year >= %s AND m2.release_year <= %s"
                    params.extend([year_from, year_to])
                elif release_year:
                    sql += " AND m2.release_year = %s"
                    params.append(release_year)

                sql += """
                    )
                """
                cur.execute(sql, tuple(params))

            # Case 3: General fallback
            else:
                sql = """
                    SELECT
                        m.title AS movie_title,
                        m.release_year,
                        m.director,
                        g.genre,
                        l.city,
                        l.state,
                        a.name AS actor_name
                    FROM movies m
                    LEFT JOIN movie_cast c ON m.movie_id = c.movie_id
                    LEFT JOIN artists a ON c.actor_id = a.actor_id
                    LEFT JOIN movie_genres g ON m.movie_id = g.movie_id
                    LEFT JOIN movie_shooting_locations l ON m.movie_id = l.movie_id
                """
                params = []

                # Add year filtering
                if year_from and year_to:
                    sql += " WHERE m.release_year >= %s AND m.release_year <= %s"
                    params.extend([year_from, year_to])
                elif release_year:
                    sql += " WHERE m.release_year = %s"
                    params.append(release_year)

                if params:
                    cur.execute(sql, tuple(params))
                else:
                    cur.execute(sql)

            raw_results = cur.fetchall()

            # ✅ Group actors per movie
            grouped_movies = {}
            for row in raw_results:
                title = row["movie_title"]
                if title not in grouped_movies:
                    grouped_movies[title] = {
                        "movie_title": title,
                        "release_year": row["release_year"],
                        "director": row["director"],
                        "genre": row["genre"],
                        "locations": [],
                        "actors": [],
                        "searched_actor_role": None  # Store the searched actor's role
                    }

                # Add unique actors only
                if row["actor_name"] and row["actor_name"] not in grouped_movies[title]["actors"]:
                    grouped_movies[title]["actors"].append(row["actor_name"])

                # Store the searched actor's character role
                if actor_name and row["actor_name"] and actor_name.lower() in row["actor_name"].lower():
                    if row.get("character_name"):
                        grouped_movies[title]["searched_actor_role"] = {
                            "character_name": row["character_name"],
                            "role_type": row.get("role_type")
                        }

                # Add unique locations only
                if row["city"] and row["state"]:
                    location = f"{row['city']}, {row['state']}"
                    if location not in grouped_movies[title]["locations"]:
                        grouped_movies[title]["locations"].append(location)

            movies_list = list(grouped_movies.values())

            cur.close()
            conn.close()
            results["moviedb"] = movies_list
        except Exception as e:
            results["moviedb_error"] = str(e)

        # ----------------------------------------------------
        # Step 3: Query MusicDB (songs + awards)
        # ----------------------------------------------------
        songs_list = []
        awards_list = []
        try:
            if movies_list:
                titles = [m["movie_title"] for m in movies_list]
                conn = mysql.connector.connect(**MUSICDB_CONFIG)
                cur = conn.cursor(dictionary=True)

                # Fetch songs
                sql = f"""
                    SELECT song_title, singer, composer, lyricist, movie_title
                    FROM songs
                    WHERE movie_title IN ({','.join(['%s'] * len(titles))})
                """
                cur.execute(sql, titles)
                songs_list = cur.fetchall()

                # Fetch awards for songs from these movies
                # Use fuzzy matching for movie titles, singer names, award categories, and award names
                # because spelling can differ across databases
                awards_sql = """
                    SELECT singer_name, award_name, category, song_title, movie_title, year_won
                    FROM singer_awards
                """
                cur.execute(awards_sql)
                all_awards = cur.fetchall()

                # Apply fuzzy matching to filter awards
                awards_list = []
                for award in all_awards:
                    award_movie = award["movie_title"]
                    award_singer = award["singer_name"]
                    award_category_db = award["category"] or ""
                    award_name_db = award["award_name"] or ""
                    award_year_db = award["year_won"]

                    # Filter 1: Check award year if specified
                    if award_year and award_year_db != award_year:
                        continue

                    # Filter 2: Check award name if specified (fuzzy matching for typos like "filmfare" vs "flim fare")
                    if award_name:
                        if not (award_name.lower() in award_name_db.lower() or
                                award_name_db.lower() in award_name.lower() or
                                fuzz.partial_ratio(award_name.lower(), award_name_db.lower()) >= 75):
                            continue

                    # Filter 3: Check award category if specified (fuzzy matching for "best actor" vs "best male actor")
                    if award_category:
                        if not (award_category.lower() in award_category_db.lower() or
                                award_category_db.lower() in award_category.lower() or
                                fuzz.partial_ratio(award_category.lower(), award_category_db.lower()) >= 70):
                            continue

                    # Filter 4: Check if movie title matches any of our searched movies (fuzzy)
                    movie_matched = False
                    if titles:
                        for movie_title in titles:
                            # Use case-insensitive partial matching
                            if (movie_title.lower() in award_movie.lower() or
                                award_movie.lower() in movie_title.lower() or
                                fuzz.partial_ratio(movie_title.lower(), award_movie.lower()) >= 80):
                                movie_matched = True
                                break
                    else:
                        # No specific movies searched (e.g., "all director awards in 2024")
                        movie_matched = True

                    # Filter 5: Check person (actor/singer/director) if specified
                    if movie_matched:
                        if actor_name:
                            # Check if the award's singer_name matches the searched actor
                            if (actor_name.lower() in award_singer.lower() or
                                award_singer.lower() in actor_name.lower() or
                                fuzz.partial_ratio(actor_name.lower(), award_singer.lower()) >= 70):
                                awards_list.append(award)
                        elif person_type == "director":
                            # For director awards, match director name in singer_name field
                            # (assuming awards table uses singer_name for all person types)
                            # Add award if it's a director-related category
                            if "director" in award_category_db.lower():
                                awards_list.append(award)
                        else:
                            # No specific person filter, include all awards for the movie
                            awards_list.append(award)

                cur.close()
                conn.close()
            results["musicdb"] = songs_list
            results["awards"] = awards_list
        except Exception as e:
            results["musicdb_error"] = str(e)

        # ----------------------------------------------------
        # Step 4: Query MongoDB (descriptions, watch links, ratings)
        # ----------------------------------------------------
        mongo_results = []
        try:
            if movies_list:
                movie_titles = [m["movie_title"] for m in movies_list]
                mongo_results = list(
                    mongo_movies.find(
                        {"title": {"$in": movie_titles}},
                        {
                            "_id": 0,
                            "title": 1,
                            "short_description": 1,
                            "long_description": 1,
                            "watch_links": 1,
                            "rating": 1,
                            "reviews": 1
                        }
                    )
                )
            results["mongodb"] = mongo_results
        except Exception as e:
            results["mongodb_error"] = str(e)

        # ----------------------------------------------------
        # Step 5: Merge Results (intent-aware)
        # ----------------------------------------------------
        merged_output = []
        user_intent = (parsed_query.get("intent") or "").lower()

        for m in movies_list:
            title = m["movie_title"]
            matched_songs = []
            matched_awards = []
            matched_links = []
            matched_description = None
            title_confidence = []

            # --- Song Matching ---
            for s in songs_list:
                if s["movie_title"] == title:
                    matched_songs.append(s)
                    title_confidence.append({"movie_title": s["movie_title"], "confidence": 1.0})
                # Simple case-insensitive matching to save API quota
                elif s["movie_title"].lower() == title.lower():
                    matched_songs.append(s)
                    title_confidence.append({"movie_title": s["movie_title"], "confidence": 0.95})

            # --- Awards Matching ---
            for award in awards_list:
                if award["movie_title"] == title:
                    matched_awards.append(award)
                # Simple case-insensitive matching to save API quota
                elif award["movie_title"].lower() == title.lower():
                    matched_awards.append(award)

            # --- Mongo (streaming link + descriptions + ratings) matching ---
            matched_long_description = None
            matched_rating = None
            matched_reviews = []

            for mo in mongo_results:
                if mo["title"] == title:
                    matched_links = mo.get("watch_links", [])
                    matched_description = mo.get("short_description")
                    matched_long_description = mo.get("long_description")
                    matched_rating = mo.get("rating")
                    matched_reviews = mo.get("reviews", [])
                    title_confidence.append({"mongo_title": mo["title"], "confidence": 1.0})
                    break
                # Simple case-insensitive matching to save API quota
                elif mo["title"].lower() == title.lower():
                    matched_links = mo.get("watch_links", [])
                    matched_description = mo.get("short_description")
                    matched_long_description = mo.get("long_description")
                    matched_rating = mo.get("rating")
                    matched_reviews = mo.get("reviews", [])
                    title_confidence.append({"mongo_title": mo["title"], "confidence": 0.95})
                    break

            # --- Intent-Aware Output ---
            # Filter output based on user's specific intent
            if user_intent == "list_movie_names":
                # User wants ONLY movie names
                movie_entry = {
                    "movie_title": title
                }
            elif user_intent == "fetch_actor_role":
                # User wants ONLY the actor's role/character in this movie
                movie_entry = {
                    "movie_title": title
                }
                if m.get("searched_actor_role"):
                    movie_entry["role"] = m["searched_actor_role"]["character_name"]
                    movie_entry["role_type"] = m["searched_actor_role"]["role_type"]
            elif user_intent == "list_song_names":
                # User wants ONLY song names
                movie_entry = {
                    "movie_title": title,
                    "songs": [s["song_title"] for s in matched_songs]  # Only song titles
                }
            elif user_intent == "fetch_song_details":
                # User wants full song details
                movie_entry = {
                    "movie_title": title,
                    "songs": matched_songs  # Full song info
                }
            elif user_intent == "fetch_streaming_links":
                # User wants only streaming links
                movie_entry = {
                    "movie_title": title,
                    "streaming_links": matched_links
                }
            elif user_intent == "fetch_description":
                # User wants ONLY description/plot/synopsis
                movie_entry = {
                    "movie_title": title,
                    "short_description": matched_description,
                    "long_description": matched_long_description,
                    "release_year": m["release_year"]
                }
            elif user_intent == "fetch_rating":
                # User wants ONLY rating and reviews
                movie_entry = {
                    "movie_title": title,
                    "rating": matched_rating,
                    "reviews": matched_reviews
                }
            elif user_intent == "fetch_awards":
                # User wants ONLY awards won by actor
                movie_entry = {
                    "movie_title": title,
                    "release_year": m["release_year"],
                    "awards": matched_awards
                }
            elif user_intent == "fetch_movie_details":
                # User wants full movie details (including songs and streaming)
                movie_entry = {
                    "movie_title": title,
                    "short_description": matched_description,  # Short description from MongoDB
                    "long_description": matched_long_description,  # Full description from MongoDB
                    "rating": matched_rating,  # Rating from MongoDB
                    "release_year": m["release_year"],
                    "director": m["director"],
                    "genre": m["genre"],
                    "locations": m["locations"],
                    "actors": m["actors"],
                    "songs": matched_songs,  # Include songs for full details
                    "awards": matched_awards,  # Include awards for songs
                    "streaming_links": matched_links,  # Include streaming links
                    "reviews": matched_reviews  # Reviews from MongoDB
                }
            else:
                # Default: return everything
                movie_entry = {
                    "movie_title": title,
                    "short_description": matched_description,  # Short description from MongoDB
                    "long_description": matched_long_description,  # Full description from MongoDB
                    "rating": matched_rating,  # Rating from MongoDB
                    "release_year": m["release_year"],
                    "director": m["director"],
                    "genre": m["genre"],
                    "locations": m["locations"],
                    "actors": m["actors"],
                    "match_confidence": title_confidence,
                    "songs": matched_songs,
                    "awards": matched_awards,
                    "streaming_links": matched_links,
                    "reviews": matched_reviews  # Reviews from MongoDB
                }

                # Add searched actor's role if available
                if m.get("searched_actor_role"):
                    movie_entry["actor_role"] = m["searched_actor_role"]

            merged_output.append(movie_entry)

        # ----------------------------------------------------
        # Step 6: Final Response
        # ----------------------------------------------------
        response = {
            "parsed": parsed_query,
            "CineMusiqResult": merged_output
        }

        # Add actor bio if searching by actor (but NOT for fetch_actor_role intent)
        if actor_info and user_intent != "fetch_actor_role":
            response["actor_info"] = {
                "name": actor_info.get("name"),
                "bio": actor_info.get("bio"),  # Actor biography/description
                "date_of_birth": str(actor_info.get("date_of_birth")) if actor_info.get("date_of_birth") else None,
                "place_of_birth": actor_info.get("place_of_birth"),
                "gender": actor_info.get("gender"),
                "roles": actor_info.get("role")  # JSON field with roles
            }

        # Add fuzzy matching corrections if any
        if fuzzy_corrections:
            response["fuzzy_corrections"] = fuzzy_corrections

        # Filter response based on user intent flags
        response = filter_response_by_intent(response, parsed_query)

        # ----------------------------------------------------
        # GLOBAL FALLBACK: Use Gemini if results are empty
        # ----------------------------------------------------
        results = response.get("CineMusiqResult", [])

        # Check if results are empty and not already a fallback response
        if not results and not response.get("is_fallback"):
            print("\n⚠️ EMPTY RESULTS - Activating Gemini fallback...")

            # Determine what was being searched for
            search_context = {
                "searched_for": "",
                "reason": "No results found in database",
                "partial_results": ""
            }

            if actor_name:
                search_context["searched_for"] = f"Actor: {actor_name}"
                if user_intent == "fetch_all":
                    search_context["reason"] = "Actor not found in database"
            elif movie_title:
                search_context["searched_for"] = f"Movie: {movie_title}"
                search_context["reason"] = "Movie not found in database"
            elif song_title:
                search_context["searched_for"] = f"Song: {song_title}"
                search_context["reason"] = "Song not found in database"
            elif award_name or award_category:
                search_context["searched_for"] = f"Awards: {award_name or award_category}"
                search_context["reason"] = "No awards found in database"
            else:
                search_context["searched_for"] = "General query about Bollywood"
                search_context["reason"] = "No matching data in database"

            # Get Gemini fallback answer
            fallback_response = gemini_fallback_answer(
                query=query_text,
                context=search_context
            )

            print("✓ Gemini fallback answer generated")

            return JSONResponse(content={
                "parsed": parsed_query,
                "CineMusiqResult": [],
                "gemini_answer": fallback_response.get("answer"),
                "source": fallback_response.get("source"),
                "confidence": fallback_response.get("confidence"),
                "message": "No results found in database. Showing answer from AI knowledge base.",
                "is_fallback": True,
                "search_context": search_context
            })

        return JSONResponse(content=response)

    except Exception as e:
        print("ERROR - Internal Server Error:", e)
        import traceback
        traceback.print_exc()
        return JSONResponse(content={"error": str(e)}, status_code=500)


# ----------------------------------------------------
# Gemini Chat Mode Endpoint
# ----------------------------------------------------
@app.post("/chat", response_model=dict, tags=["Gemini Chat"], summary="Chat with Gemini AI about Bollywood")
async def chat_api(request_data: QueryRequest):
    """
    Chat mode: Every query goes directly to Gemini AI for conversational answers
    about Bollywood movies, actors, singers, and awards.
    """
    try:
        query_text = request_data.q

        print(f"\n{'='*60}")
        print(f"💬 CHAT MODE QUERY: {query_text}")
        print(f"{'='*60}")

        # Get answer from Gemini
        chat_response = gemini_chat_answer(query_text)

        print(f"✓ Chat response generated")

        # Check if we got structured data
        if chat_response.get("mode") == "structured":
            return JSONResponse(content={
                "query": query_text,
                "structured_data": chat_response.get("structured_data"),
                "type": chat_response.get("type"),
                "items": chat_response.get("items"),
                "count": chat_response.get("count"),
                "source": chat_response.get("source"),
                "mode": "structured",
                "is_chat_mode": True,
                "CineMusiqResult": []
            })
        else:
            # Fallback to text mode
            return JSONResponse(content={
                "query": query_text,
                "gemini_answer": chat_response.get("answer"),
                "source": chat_response.get("source"),
                "mode": chat_response.get("mode", "text"),
                "is_chat_mode": True,
                "CineMusiqResult": []
            })

    except Exception as e:
        print(f"ERROR - Chat mode error: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(content={
            "error": str(e),
            "gemini_answer": "I apologize, but I encountered an error. Please try again.",
            "is_chat_mode": True
        }, status_code=500)


# ----------------------------------------------------
# Config Check Endpoint
# ----------------------------------------------------
@app.get("/config-check")
def config_check():
    """Check if DBs and Mongo are reachable"""
    status = {}

    try:
        mysql.connector.connect(**MOVIEDB_CONFIG).close()
        status["moviedb"] = "✅ Connected"
    except Exception as e:
        status["moviedb"] = f"❌ {e}"

    try:
        mysql.connector.connect(**MUSICDB_CONFIG).close()
        status["musicdb"] = "✅ Connected"
    except Exception as e:
        status["musicdb"] = f"❌ {e}"

    try:
        mongo_client.server_info()
        status["mongodb"] = "✅ Connected"
    except Exception as e:
        status["mongodb"] = f"❌ {e}"

    return JSONResponse(content=status)

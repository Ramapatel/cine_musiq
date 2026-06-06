import google.generativeai as genai
import os
from dotenv import load_dotenv
from prompt_rewriter import PromptRewriter
import requests
import json
import re
from fuzzywuzzy import fuzz

# ----------------------------------------------------
# Load environment variables
# ----------------------------------------------------
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# ----------------------------------------------------
# MODEL CONFIG
# ----------------------------------------------------
MODEL = "models/gemini-2.5-flash"
OPEN_LLM_ENABLED = os.getenv("OPEN_LLM_ENABLED", "true").lower() == "true"
OPEN_LLM_API_URL = os.getenv("OPEN_LLM_API_URL", "http://localhost:8080/v1/chat/completions")
LLM_MODE = os.getenv("LLM_MODE", "auto")  # Options: "auto", "gemini", "open", "both"

# Initialize prompt rewriter for open LLMs
prompt_rewriter = PromptRewriter()

# ----------------------------------------------------
# QUERY PREPROCESSING: Extract Keywords & Simplify
# ----------------------------------------------------

def preprocess_query(query_text: str):
    """
    Preprocesses long, complex queries by:
    1. Extracting keywords and entities
    2. Identifying query intent patterns
    3. Decomposing into structured components
    4. Simplifying and cleaning the query

    Returns: simplified query string and extracted metadata
    """
    original_query = query_text.strip()
    query_lower = original_query.lower()

    # Define keyword categories with fuzzy matching
    keyword_patterns = {
        'person_type': {
            'actor': ['actor', 'actress', 'actors', 'actrs', 'hero', 'heroine'],
            'singer': ['singer', 'singers', 'playback singer', 'vocalist', 'music director'],
            'director': ['director', 'directors', 'filmmaker', 'helmer']
        },
        'info_type': {
            'biography': ['bio', 'biography', 'life story', 'background', 'about', 'born', 'birthplace'],
            'movies': ['movie', 'movies', 'film', 'films', 'filmography', 'movie name', 'movie names'],
            'songs': ['song', 'songs', 'track', 'tracks', 'music'],
            'awards': ['award', 'awards', 'prize', 'won', 'winner', 'accolade'],
            'role': ['role', 'character', 'played', 'portrayed', 'acted as']
        },
        'quantity': {
            'multiple': ['multiple', 'many', 'several', 'more than one', 'more than 1'],
            'all': ['all', 'every', 'each'],
            'count': r'\d+\s*(or more|plus|awards?|movies?)'
        },
        'genre': {
            'genres': ['drama', 'action', 'comedy', 'romance', 'thriller', 'horror', 'sci-fi',
                      'historical', 'biopic', 'musical', 'crime', 'mystery']
        },
        'time': {
            'year': r'\b(19|20)\d{2}\b',
            'year_range': r'between\s+(\d{4})\s+and\s+(\d{4})|from\s+(\d{4})\s+to\s+(\d{4})',
            'recent': ['recent', 'latest', 'new', 'current']
        },
        'award_providers': {
            'providers': ['filmfare', 'iifa', 'national film', 'zee cine', 'screen', 'stardust']
        }
    }

    # Extract metadata
    extracted = {
        'person_type': None,
        'info_types': [],
        'entities': [],
        'genres': [],
        'years': [],
        'quantity_modifiers': [],
        'award_providers': []
    }

    # 1. Extract person type
    for person_type, keywords in keyword_patterns['person_type'].items():
        for keyword in keywords:
            if keyword in query_lower:
                extracted['person_type'] = person_type
                break
        if extracted['person_type']:
            break

    # 2. Extract information types
    for info_type, keywords in keyword_patterns['info_type'].items():
        for keyword in keywords:
            if keyword in query_lower:
                if info_type not in extracted['info_types']:
                    extracted['info_types'].append(info_type)

    # 3. Extract genres (for multi-genre queries)
    for genre in keyword_patterns['genre']['genres']:
        if genre in query_lower:
            extracted['genres'].append(genre)

    # 4. Extract years
    year_matches = re.findall(r'\b(19|20)\d{2}\b', query_lower)
    extracted['years'] = list(set(year_matches))

    # 5. Extract quantity modifiers
    for quantity_type, keywords in keyword_patterns['quantity'].items():
        if quantity_type == 'count':
            continue
        for keyword in keywords:
            if keyword in query_lower:
                extracted['quantity_modifiers'].append(quantity_type)

    # 6. Extract award providers
    for provider in keyword_patterns['award_providers']['providers']:
        if provider in query_lower:
            extracted['award_providers'].append(provider)

    # 7. Extract entity names (capitalized words, likely names)
    # Match sequences of capitalized words (e.g., "Shahrukh Khan", "Vicky Kaushal")
    name_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
    potential_names = re.findall(name_pattern, original_query)
    extracted['entities'] = potential_names

    # Build simplified query
    simplified_components = []

    # Add person type
    if extracted['person_type']:
        simplified_components.append(extracted['person_type'])

    # Add entity names
    if extracted['entities']:
        simplified_components.extend(extracted['entities'])

    # Add info types
    simplified_components.extend(extracted['info_types'])

    # Add genres
    if extracted['genres']:
        if len(extracted['genres']) > 1:
            simplified_components.append(f"in {' and '.join(extracted['genres'])} genres")
        else:
            simplified_components.append(f"{extracted['genres'][0]} genre")

    # Add years
    if extracted['years']:
        simplified_components.extend(extracted['years'])

    # Add quantity modifiers
    if 'multiple' in extracted['quantity_modifiers']:
        simplified_components.append("multiple")

    # Add award providers
    if extracted['award_providers']:
        simplified_components.extend(extracted['award_providers'])

    # Create simplified query
    if simplified_components:
        simplified_query = ' '.join(simplified_components)
    else:
        # If no components extracted, use original query
        simplified_query = original_query

    print(f"\n[QUERY PREPROCESSING]")
    print(f"Original: {original_query}")
    print(f"Simplified: {simplified_query}")
    print(f"Extracted metadata: {extracted}")

    return {
        'original_query': original_query,
        'simplified_query': simplified_query,
        'metadata': extracted
    }

# ----------------------------------------------------
# OPEN LLM: Parse Query
# ----------------------------------------------------
def open_llm_parse_query(query_text: str):
    """
    Uses an open-source LLM (Llama, Mistral, etc.) to parse the user's query.
    Prompts are re-written using the PromptRewriter for better open LLM compatibility.
    """
    try:
        # Re-write prompt for open LLMs
        rewrite_result = prompt_rewriter.rewrite_query_decomposition_prompt(query_text)
        rewritten_prompt = rewrite_result["rewritten_prompt"]

        # Call open LLM API
        response = requests.post(
            OPEN_LLM_API_URL,
            json={
                "messages": [
                    {"role": "system", "content": "You are a precise information extraction assistant."},
                    {"role": "user", "content": rewritten_prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 500
            },
            timeout=10
        )

        if response.status_code == 200:
            result_text = response.json()["choices"][0]["message"]["content"].strip()

            # Clean JSON markers
            if result_text.startswith("```json"):
                result_text = result_text.replace("```json", "").replace("```", "")

            parsed_result = json.loads(result_text)
            print(f"[OPEN LLM] Successfully parsed query using open-source LLM")
            return parsed_result
        else:
            raise Exception(f"Open LLM API returned status {response.status_code}")

    except Exception as e:
        print(f"[OPEN LLM] Error: {e}")
        raise


# ----------------------------------------------------
# GEMINI: Parse Query (Original)
# ----------------------------------------------------
def gemini_parse_query(query_text: str):
    """
    Uses Gemini to parse the user's query and extract structured info.
    ✅ Strict extraction — no autofill or hallucination
    ✅ Returns minimal, user-intent-based fields
    """

    prompt = f"""
    You are an information extraction system for a federated movie-music search.

    Extract entities AND determine what the user wants to retrieve.

    Intent categories:
    - "list_movie_names" - User wants ONLY movie titles/names (e.g., "list all movies", "movie names", "which movies")
    - "list_song_names" - User wants ONLY song titles/names (e.g., "list songs", "song names", "which songs")
    - "fetch_movie_details" - User wants FULL movie information including descriptions (e.g., "tell me about", "details of", "information on", "what is the movie about", "describe", "synopsis", "plot", "story")
    - "fetch_song_details" - User wants FULL song information with singers, composers, etc.
    - "fetch_streaming_links" - User wants watch/stream links (e.g., "where to watch", "streaming on", "watch online")
    - "fetch_description" - User wants ONLY description/plot/synopsis (e.g., "description of", "what is movie about", "plot of", "synopsis")
    - "fetch_rating" - User wants ONLY rating/reviews (e.g., "rating of", "reviews of", "how is the movie")
    - "fetch_awards" - User wants awards information (e.g., "salman all awards", "best actor award 2025", "filmfare awards 2022", "director awards 2024")
    - "fetch_award_providers" - User wants list of award providers/organizations (e.g., "how many award providers", "all award names")
    - "fetch_actor_role" - User wants ONLY the actor's role/character name in a specific movie (e.g., "role of X in Y", "character name", "what role")
    - "fetch_actors_multi_genre" - User wants actors who worked in MULTIPLE genres (e.g., "actors in both drama and action", "actors who did comedy and romance")
    - "fetch_all" - User wants everything

    IMPORTANT RULES:
    1. If the query is ONLY an actor name (e.g., "vicky kaushal", "shahrukh khan") with NO other context, use "fetch_all" intent
    2. If the query says "actor name movies" or "actor name all movies" without specifying "names only", use "fetch_all" intent
    3. Only use "list_movie_names" when user explicitly asks for JUST the names/titles
    4. Only use "list_song_names" when user explicitly asks for JUST the song names
    5. If query asks for "role", "character", or "played" with both actor and movie name, use "fetch_actor_role"
    6. Extract year ranges: if query mentions "between X and Y" or "from X to Y" for years, extract both year_from and year_to
    7. Extract single year: if query mentions a specific year (e.g., "movies in 2020"), extract it as release_year
    8. If query mentions a song name/title, extract it as song_title and use "fetch_song_details" intent to find movie and actor info
    9. For award queries, extract: award_category (e.g., "best actor", "best director"), award_name (e.g., "filmfare", "iifa"), award_year (year the award was won)
    10. If query asks "how many award providers" or "all award names", use "fetch_award_providers" intent
    11. Award categories include: "best actor", "best actress", "best director", "best movie", "best singer", etc.
    12. For person-type specific queries, set person_type based on keywords:
        - "actor" or "actress" → person_type = "actor"
        - "singer" or "playback singer" → person_type = "singer"
        - "director" or "filmmaker" → person_type = "director"
    13. For award queries about specific person types (e.g., "actors who got awards", "director awards"), set person_type and use "fetch_awards" intent
    14. If query says "all winners" or "all awards" with award provider name and year, extract award_name and award_year, use "fetch_awards" intent
    15. Recognize award provider names: "filmfare", "iifa", "national film", "zee cine", "screen", etc.
    16. For multi-genre queries (e.g., "actors in both drama and action"), extract genres as array in "genres" field and use "fetch_actors_multi_genre" intent
    17. Automatically correct common spelling mistakes: "sort" → "short", "actrs" → "actors", "moive" → "movie", "biograpy" → "biography", "discription" → "description", "descriptn" → "description"
    18. IMPORTANT - Output Control Flags (what user wants to see):
        - "include_biography": true if user asks for "bio", "biography", "life story", "about actor", "born", "background"
        - "include_movies": true ONLY if user explicitly asks for "movie names", "movie list", "filmography", "which movies". DO NOT set to true for queries about movie descriptions or plots.
        - "include_songs": true if user asks for "songs", "tracks", "music", "song names"
        - "include_awards": true if user asks for "awards", "won", "prizes", "accolades"
        - "include_description": true if user asks for "description", "plot", "story", "synopsis", "about movie", "what is it about" (also handles "discription")
        - "include_short_description": true if user asks for "short description", "short discription", "brief", "summary", "short plot"
        - "include_long_description": true if user asks for "long description", "long discription", "detailed", "full story", "complete plot"
        - "include_rating": true if user asks for "rating", "reviews", "how good", "imdb rating"
        - "include_role": true if user asks for "role", "character", "played as"
        - "include_genre": true if user asks for "genre", "type of movie", "category"
        - "include_release_year": true if user asks for "release year", "when released", "year"
        - "include_cast": true if user asks for "cast", "actors", "star cast", "who acted"
        - "include_director": true if user asks for "director", "directed by", "filmmaker"
    19. If query asks for "multiple awards", "more than one award", "more than X awards", extract min_award_count (e.g., "more than one" = 2, "multiple" = 2, "at least 3" = 3)
    20. Automatically correct common spelling mistakes: "sort" → "short", "actrs" → "actors", "moive" → "movie", "biograpy" → "biography"
    21. DEFAULT BEHAVIOR: If user doesn't specify what they want, include everything relevant (biography, movies, awards, description - based on intent)

    Examples:
    Query: "vicky kaushal"
    {{
      "actor_name": "vicky kaushal",
      "release_year": null,
      "year_from": null,
      "year_to": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": null,
      "intent": "fetch_all"
    }}

    Query: "vicky kaushal movies"
    {{
      "actor_name": "vicky kaushal",
      "release_year": null,
      "movie_title": null,
      "genre": null,
      "intent": "fetch_all"
    }}

    Query: "vicky kaushal all movie name"
    {{
      "actor_name": "vicky kaushal",
      "release_year": null,
      "movie_title": null,
      "genre": null,
      "intent": "fetch_all"
    }}

    Query: "only movie names of vicky kaushal"
    {{
      "actor_name": "vicky kaushal",
      "release_year": null,
      "movie_title": null,
      "genre": null,
      "intent": "list_movie_names"
    }}

    Query: "tell me about Chhaava"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "Chhaava",
      "genre": null,
      "intent": "fetch_movie_details"
    }}

    Query: "songs from Animal"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "Animal",
      "genre": null,
      "intent": "list_song_names"
    }}

    Query: "show me songs from Animal with singers"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "Animal",
      "genre": null,
      "intent": "fetch_song_details"
    }}

    Query: "Rashmika chhaava movie role name"
    {{
      "actor_name": "Rashmika",
      "release_year": null,
      "movie_title": "chhaava",
      "genre": null,
      "intent": "fetch_actor_role"
    }}

    Query: "what role did vicky kaushal play in chhaava"
    {{
      "actor_name": "vicky kaushal",
      "release_year": null,
      "year_from": null,
      "year_to": null,
      "movie_title": "chhaava",
      "genre": null,
      "intent": "fetch_actor_role"
    }}

    Query: "show me all movies between 2020 and 2025"
    {{
      "actor_name": null,
      "release_year": null,
      "year_from": 2020,
      "year_to": 2025,
      "movie_title": null,
      "genre": null,
      "intent": "fetch_all"
    }}

    Query: "movies from 2018 to 2022"
    {{
      "actor_name": null,
      "release_year": null,
      "year_from": 2018,
      "year_to": 2022,
      "movie_title": null,
      "genre": null,
      "intent": "fetch_all"
    }}

    Query: "vicky kaushal movies in 2020"
    {{
      "actor_name": "vicky kaushal",
      "release_year": 2020,
      "year_from": null,
      "year_to": null,
      "movie_title": null,
      "genre": null,
      "intent": "fetch_all"
    }}

    Query: "what is Chhaava movie about"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "Chhaava",
      "genre": null,
      "intent": "fetch_description"
    }}

    Query: "plot of Animal movie"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "Animal",
      "genre": null,
      "intent": "fetch_description"
    }}

    Query: "where can I watch 3 Idiots"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "3 Idiots",
      "genre": null,
      "intent": "fetch_streaming_links"
    }}

    Query: "rating of Pathaan"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "Pathaan",
      "genre": null,
      "intent": "fetch_rating"
    }}

    Query: "reviews of Jawan movie"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": "Jawan",
      "song_title": null,
      "genre": null,
      "intent": "fetch_rating"
    }}

    Query: "papa khete hain song movie and actor name"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": "papa khete hain",
      "genre": null,
      "intent": "fetch_song_details"
    }}

    Query: "which movie has the song tum hi ho"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": "tum hi ho",
      "genre": null,
      "intent": "fetch_song_details"
    }}

    Query: "kesariya song actors"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": "kesariya",
      "genre": null,
      "intent": "fetch_song_details"
    }}

    Query: "salman all awards"
    {{
      "actor_name": "salman",
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "intent": "fetch_awards"
    }}

    Query: "vicky kaushal awards"
    {{
      "actor_name": "vicky kaushal",
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "intent": "fetch_awards"
    }}

    Query: "awards won by shahrukh khan"
    {{
      "actor_name": "shahrukh khan",
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": null,
      "intent": "fetch_awards"
    }}

    Query: "all director name who got award in 2024"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": 2024,
      "person_type": "director",
      "intent": "fetch_awards"
    }}

    Query: "best actor award winner in 2025"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": "best actor",
      "award_name": null,
      "award_year": 2025,
      "person_type": "actor",
      "intent": "fetch_awards"
    }}

    Query: "best movie award in filmfare award in 2022"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": "best movie",
      "award_name": "filmfare",
      "award_year": 2022,
      "person_type": null,
      "intent": "fetch_awards"
    }}

    Query: "how many award provider are there"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": null,
      "intent": "fetch_award_providers"
    }}

    Query: "give me all actor name who got multiple award in same year"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": "actor",
      "intent": "fetch_awards",
      "min_award_count": 2
    }}

    Query: "give me all actor bio who got more than one award"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": "actor",
      "intent": "fetch_awards",
      "include_biography": true,
      "min_award_count": 2
    }}

    Query: "singers who won awards in 2023"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": 2023,
      "person_type": "singer",
      "intent": "fetch_awards"
    }}

    Query: "filmfare best director 2023"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": "best director",
      "award_name": "filmfare",
      "award_year": 2023,
      "person_type": "director",
      "intent": "fetch_awards"
    }}

    Query: "filmfare all winners in 2025"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": "filmfare",
      "award_year": 2025,
      "person_type": null,
      "intent": "fetch_awards"
    }}

    Query: "iifa awards 2024 all winners"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": "iifa",
      "award_year": 2024,
      "person_type": null,
      "intent": "fetch_awards"
    }}

    Query: "all national film award winners 2023"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": "national film",
      "award_year": 2023,
      "person_type": null,
      "intent": "fetch_awards"
    }}

    Query: "all movie name awarded in 2024"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "award_category": null,
      "award_name": null,
      "award_year": 2024,
      "person_type": null,
      "intent": "fetch_awards"
    }}

    Query: "which movies won awards in 2023"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "genres": null,
      "award_category": null,
      "award_name": null,
      "award_year": 2023,
      "person_type": null,
      "intent": "fetch_awards"
    }}

    Query: "give me all movie name where an actor has acted in both drama and action movie. for all this actors give there sort biography"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "genres": ["drama", "action"],
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": null,
      "intent": "fetch_actors_multi_genre",
      "include_biography": true,
      "include_movies": true,
      "corrected_query": "give me all movie names where an actor has acted in both drama and action movie. for all these actors give their short biography"
    }}

    Query: "actors who did comedy and romance"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "genres": ["comedy", "romance"],
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": null,
      "intent": "fetch_actors_multi_genre",
      "include_biography": false,
      "include_movies": false
    }}

    Query: "actors in both action and historical movies with there short bio"
    {{
      "actor_name": null,
      "release_year": null,
      "movie_title": null,
      "song_title": null,
      "genre": null,
      "genres": ["action", "historical"],
      "award_category": null,
      "award_name": null,
      "award_year": null,
      "person_type": null,
      "intent": "fetch_actors_multi_genre",
      "include_biography": true,
      "include_movies": false,
      "corrected_query": "actors in both action and historical movies with their short bio"
    }}

    COMPREHENSIVE EXAMPLES - All Combinations:

    Query: "give me bio and awards of Vicky Kaushal"
    {{
      "actor_name": "vicky kaushal",
      "intent": "fetch_all",
      "include_biography": true,
      "include_awards": true,
      "include_movies": false,
      "include_songs": false
    }}

    Query: "tell me about Uri movie - plot, cast, and rating"
    {{
      "movie_title": "Uri",
      "intent": "fetch_movie_details",
      "include_description": true,
      "include_cast": true,
      "include_rating": true,
      "include_songs": false,
      "include_awards": false
    }}

    Query: "short description of Chhaava"
    {{
      "movie_title": "Chhaava",
      "intent": "fetch_description",
      "include_short_description": true,
      "include_long_description": false
    }}

    Query: "full detailed story of Dangal movie"
    {{
      "movie_title": "Dangal",
      "intent": "fetch_description",
      "include_long_description": true,
      "include_short_description": false
    }}

    Query: "Vicky Kaushal bio, movies, songs, and awards"
    {{
      "actor_name": "vicky kaushal",
      "intent": "fetch_all",
      "include_biography": true,
      "include_movies": true,
      "include_songs": true,
      "include_awards": true
    }}

    Query: "songs of movie Dilwale"
    {{
      "movie_title": "Dilwale",
      "intent": "fetch_song_details",
      "include_songs": true,
      "include_movies": false,
      "include_description": false
    }}

    Query: "Vicky Kaushal only movies"
    {{
      "actor_name": "vicky kaushal",
      "intent": "list_movie_names",
      "include_movies": true,
      "include_biography": false,
      "include_songs": false,
      "include_awards": false
    }}

    Query: "actor bio who won multiple awards"
    {{
      "person_type": "actor",
      "intent": "fetch_awards",
      "include_biography": true,
      "include_awards": true,
      "include_movies": false,
      "min_award_count": 2
    }}

    Query: "movies of Salman Khan with short description and ratings"
    {{
      "actor_name": "salman khan",
      "intent": "fetch_all",
      "include_movies": true,
      "include_short_description": true,
      "include_rating": true,
      "include_biography": false,
      "include_songs": false,
      "include_awards": false
    }}

    Query: "tell me genre and director of Chhaava"
    {{
      "movie_title": "Chhaava",
      "intent": "fetch_movie_details",
      "include_genre": true,
      "include_director": true,
      "include_description": false,
      "include_cast": false
    }}

    Query: "Vicky Kaushal role in Uri"
    {{
      "actor_name": "vicky kaushal",
      "movie_title": "Uri",
      "intent": "fetch_actor_role",
      "include_role": true
    }}

    Query: "give me short description of all movies who got awards in any categories"
    {{
      "movie_title": null,
      "intent": "fetch_awards",
      "include_short_description": true,
      "include_awards": true,
      "include_movies": false,
      "include_biography": false
    }}

    Query: "give me short discription of the all movies who got awards in any categories"
    {{
      "movie_title": null,
      "intent": "fetch_awards",
      "include_short_description": true,
      "include_awards": true,
      "include_movies": false,
      "include_biography": false
    }}

    Query: "give me all movie discription for the movie who won award in any category"
    {{
      "movie_title": null,
      "intent": "fetch_awards",
      "include_description": true,
      "include_awards": true,
      "include_movies": false,
      "include_biography": false
    }}

    Query: "movies that won awards with their plot"
    {{
      "movie_title": null,
      "intent": "fetch_awards",
      "include_description": true,
      "include_awards": true,
      "include_movies": false,
      "include_biography": false
    }}

    CRITICAL RULES:
    1. ONLY set include_* flags to true when user explicitly asks for that information
    2. When user asks for "description" or "plot" of movies with awards, set include_short_description or include_long_description to true
    3. DO NOT set include_movies to true unless user asks for "movie names" or "list of movies"
    4. Handle spelling mistakes: "discription" = "description", "sort" = "short"
    5. If user doesn't specify what they want, set all include_* flags to false EXCEPT for fetch_all intent

    Respond ONLY in JSON format.

    User Query: "{query_text}"
    """

    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Clean and ensure valid JSON
        import json
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "")
        result = json.loads(text)
        return result
    except Exception as e:
        print("WARNING - Gemini parsing error:", e)
        print("Using simple keyword-based fallback parser...")

        # Simple fallback parser when Gemini is unavailable
        query_lower = query_text.lower()

        # Try to extract actor name from common patterns
        actor_name = None
        if "vicky" in query_lower:
            actor_name = "vicky kaushal"
        elif "shahrukh" in query_lower or "srk" in query_lower or "shah rukh" in query_lower:
            actor_name = "shah rukh khan"
        elif "salman" in query_lower:
            actor_name = "salman khan"
        elif "aamir" in query_lower:
            actor_name = "aamir khan"
        elif "akshay" in query_lower:
            actor_name = "akshay kumar"
        elif "hrithik" in query_lower:
            actor_name = "hrithik roshan"
        elif "ranbir" in query_lower:
            actor_name = "ranbir kapoor"
        elif "ranveer" in query_lower:
            actor_name = "ranveer singh"
        elif "deepika" in query_lower:
            actor_name = "deepika padukone"
        elif "priyanka" in query_lower:
            actor_name = "priyanka chopra"
        elif "katrina" in query_lower:
            actor_name = "katrina kaif"
        elif "alia" in query_lower:
            actor_name = "alia bhatt"

        # Determine intent and extract award info
        intent = "fetch_all"
        award_name = None
        award_year = None
        award_category = None
        person_type = None

        # Check for award queries
        if "award" in query_lower or "winner" in query_lower:
            intent = "fetch_awards"

            # Extract award provider
            if "filmfare" in query_lower or "film fare" in query_lower:
                award_name = "filmfare"
            elif "iifa" in query_lower:
                award_name = "iifa"
            elif "national" in query_lower and "film" in query_lower:
                award_name = "national film"
            elif "zee" in query_lower and "cine" in query_lower:
                award_name = "zee cine"
            elif "screen" in query_lower:
                award_name = "screen"

            # Extract year (look for 4-digit number)
            import re
            year_match = re.search(r'\b(20\d{2}|19\d{2})\b', query_lower)
            if year_match:
                award_year = int(year_match.group(1))

            # Extract category
            if "best actor" in query_lower:
                award_category = "best actor"
            elif "best director" in query_lower:
                award_category = "best director"
                person_type = "director"
            elif "best movie" in query_lower or "best film" in query_lower:
                award_category = "best movie"

            # Check for director queries
            if "director" in query_lower and not award_category:
                person_type = "director"

        # Check for award provider query
        if "how many" in query_lower and ("award" in query_lower and "provider" in query_lower):
            intent = "fetch_award_providers"

        # Check for movie name list
        if "name" in query_lower and ("only" in query_lower or "just" in query_lower):
            intent = "list_movie_names"

        return {
            "actor_name": actor_name,
            "release_year": None,
            "year_from": None,
            "year_to": None,
            "movie_title": None,
            "song_title": None,
            "genre": None,
            "award_category": award_category,
            "award_name": award_name,
            "award_year": award_year,
            "person_type": person_type,
            "intent": intent
        }


# ----------------------------------------------------
# SMART LLM: Parse Query with Fallback
# ----------------------------------------------------
def llm_parse_query(query_text: str):
    """
    Smart LLM parser with multiple modes:
    - "auto": Try open LLM first, fallback to Gemini
    - "gemini": Use only Gemini
    - "open": Use only open-source LLM
    - "both": Use both and log comparison

    This implements Task 2(b): Prompt re-writing for open LLMs

    PREPROCESSING:
    Before sending to LLM, the query is preprocessed to extract keywords,
    decompose complex paragraphs, and create a simplified query.
    """

    # Step 1: Preprocess the query
    preprocessed = preprocess_query(query_text)
    simplified_query = preprocessed['simplified_query']
    metadata = preprocessed['metadata']

    # Use simplified query for LLM parsing
    query_for_llm = simplified_query

    if LLM_MODE == "gemini":
        # Use Gemini only
        print("[LLM MODE] Using Gemini only")
        return gemini_parse_query(query_for_llm)

    elif LLM_MODE == "open":
        # Use open LLM only
        print("[LLM MODE] Using Open LLM only")
        return open_llm_parse_query(query_for_llm)

    elif LLM_MODE == "both":
        # Use both for comparison (useful for testing)
        print("[LLM MODE] Using both LLMs for comparison")
        try:
            open_result = open_llm_parse_query(query_for_llm)
            print("[COMPARISON] Open LLM succeeded")
        except Exception as e:
            open_result = None
            print(f"[COMPARISON] Open LLM failed: {e}")

        try:
            gemini_result = gemini_parse_query(query_for_llm)
            print("[COMPARISON] Gemini succeeded")
        except Exception as e:
            gemini_result = None
            print(f"[COMPARISON] Gemini failed: {e}")

        # Return first successful result
        return open_result if open_result else gemini_result

    else:  # "auto" mode (default)
        # Try open LLM first, fallback to Gemini
        print("[LLM MODE] Auto mode - trying Open LLM first")

        if OPEN_LLM_ENABLED:
            try:
                result = open_llm_parse_query(query_for_llm)
                print("[SUCCESS] Open LLM parsed query successfully")
                return result
            except Exception as e:
                print(f"[FALLBACK] Open LLM failed: {e}")
                print("[FALLBACK] Switching to Gemini...")

        # Fallback to Gemini
        try:
            result = gemini_parse_query(query_for_llm)
            print("[SUCCESS] Gemini parsed query successfully")
            return result
        except Exception as e:
            print(f"[ERROR] Both LLMs failed. Error: {e}")
            raise


# ----------------------------------------------------
# LLM: Verify Title Match
# ----------------------------------------------------
def llm_verify_title_match(title1: str, title2: str):
    """
    Uses Gemini to check if two movie titles refer to the same entity.
    Returns { "same": bool, "confidence": 0.0–1.0 }.
    """

    prompt = f"""
    Determine if the following two movie titles refer to the same movie.
    Be forgiving of small variations (like "3 Idiots" vs "Three Idiots").

    Title 1: "{title1}"
    Title 2: "{title2}"

    Respond in JSON format only:
    {{
      "same": true or false,
      "confidence": float between 0.0 and 1.0
    }}
    """

    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(prompt)
        text = response.text.strip()

        import json
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "")
        result = json.loads(text)
        return result
    except Exception as e:
        print("WARNING - Gemini title verification error:", e)
        return {"same": False, "confidence": 0.0}


# ----------------------------------------------------
# GEMINI FALLBACK: Answer queries when DB has no data
# ----------------------------------------------------

def gemini_fallback_answer(query: str, context: dict = None):
    """
    When database doesn't have the requested information, ask Gemini to answer
    based on its general knowledge.

    Args:
        query: The user's original query
        context: Optional context about what was found/not found in database

    Returns:
        dict with 'answer' and 'source' fields
    """

    context_info = ""
    if context:
        if context.get("searched_for"):
            context_info += f"\n\nDatabase search attempted for: {context['searched_for']}"
        if context.get("reason"):
            context_info += f"\nReason for fallback: {context['reason']}"
        if context.get("partial_results"):
            context_info += f"\nPartial information from database: {context['partial_results']}"

    prompt = f"""You are CineMusiq, a comprehensive Bollywood and Indian Hindi Cinema information system. The user asked a question but the database doesn't have this information.

User Query: "{query}"
{context_info}

Please provide a helpful, accurate answer based on your knowledge of:
- Bollywood movies (Hindi cinema)
- Indian actors and actresses
- Bollywood directors and filmmakers
- Indian Hindi playback singers and music directors
- Filmfare, IIFA, National Film Awards, and other Indian film awards
- Movie plots, stories, and descriptions
- Actor/singer biographies and achievements

Guidelines:
1. **For Movie Descriptions:** Provide engaging 2-4 sentence plot summaries with genre, release year, and lead actors
2. **For Actor/Singer Info:** Include notable films/songs, awards won, debut year, and key achievements
3. **For Awards:** Mention specific categories, years, and the work for which award was won
4. **For Lists:** Use bullet points with relevant details (release year, director, cast, etc.)
5. **Be Specific:** Use actual Bollywood examples - movies, actors, singers from Hindi film industry
6. **Acknowledge Uncertainty:** If details are unclear, say so politely
7. **Format Nicely:** Use line breaks and structure for readability

IMPORTANT:
- Focus ONLY on Bollywood/Hindi cinema and Indian film industry
- Provide factual information about real movies, actors, and singers
- DO NOT mention that this is AI-generated or that database was missing data
- Respond directly as if you are the CineMusiq system

Respond in a natural, informative tone.
"""

    try:
        print(f"\n🤖 GEMINI FALLBACK: Generating answer for query...")
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(prompt)
        answer_text = response.text.strip()

        print(f"✓ Gemini generated answer successfully")

        return {
            "answer": answer_text,
            "source": "gemini_knowledge",
            "confidence": "Generated from AI knowledge base - may not reflect latest database updates"
        }

    except Exception as e:
        print(f"✗ Gemini fallback error: {e}")
        return {
            "answer": "I apologize, but I couldn't find this information in the database and encountered an error generating an alternative answer.",
            "source": "error",
            "error": str(e)
        }


# ----------------------------------------------------
# GEMINI CHAT MODE: Always answer with Gemini
# ----------------------------------------------------

def gemini_chat_answer(query: str):
    """
    Directly answer ANY user query using Gemini's knowledge about Bollywood.
    Returns structured, formatted data that looks like database results.

    Args:
        query: The user's natural language query

    Returns:
        dict with structured 'items' and formatting info
    """

    prompt = f"""You are CineMusiq - A BOLLYWOOD/HINDI CINEMA EXCLUSIVE database system.

🚨 CRITICAL RESTRICTION 🚨
ONLY provide information about:
✅ Bollywood movies (Hindi language films from India)
✅ Hindi film songs and music
✅ Indian Hindi cinema actors/actresses
✅ Hindi playback singers and music directors
✅ Indian film awards (Filmfare, IIFA, National Film Awards, etc.)

❌ DO NOT include:
- Hollywood movies
- Regional Indian cinema (Tamil, Telugu, Malayalam, etc.) unless it's a Hindi dubbed version
- International actors/singers
- Non-Hindi songs
- Foreign film awards

**User Query:** "{query}"

**STEP 1: Validate Query Scope**
- If query is about Hollywood/foreign cinema → Return error: "This system only supports Bollywood/Hindi cinema"
- If query is about regional cinema → Return error: "Please specify Hindi/Bollywood movies only"
- If query is valid Bollywood/Hindi → Proceed to Step 2

**STEP 2: Analyze what user wants**
Identify EXACTLY what fields the user is asking for:
- "description/plot/story" → wants: plot ONLY
- "songs/music" → wants: songs ONLY (Hindi film songs only)
- "awards" → wants: awards ONLY (Indian film awards only)
- "director" → wants: director ONLY (Bollywood directors only)
- "cast/actors in movie" → wants: cast ONLY (Bollywood actors only)
- "bio/biography" → wants: bio ONLY
- "movies" (for actor) → wants: movie list ONLY (Hindi movies only)
- Multiple requests (e.g., "plot and songs") → wants: both plot AND songs

**STEP 3: Return ONLY requested fields (BOLLYWOOD DATA ONLY)**

Return JSON with this structure:

{{
  "type": "movies" | "actors" | "singers" | "awards",
  "count": number,
  "items": [
    {{
      // Include ONLY what user asked for
      // ALWAYS include: "title" or "name" (identifier)
      // CONDITIONALLY include based on query:
      "title": "Movie Name",  // if type=movies
      "year": 2023,           // if user asked for year/date info
      "plot": "...",          // ONLY if user asked for description/plot/story
      "director": "...",      // ONLY if user asked for director
      "cast": [...],          // ONLY if user asked for cast/actors
      "songs": [...],         // ONLY if user asked for songs/music
      "awards": [...],        // ONLY if user asked for awards
      "genre": "...",         // ONLY if user asked for genre

      // For actors:
      "name": "Actor Name",   // if type=actors
      "bio": "...",           // ONLY if user asked for bio/biography
      "debut": "Movie (Year)",// ONLY if user asked for debut
      "notable_movies": [     // ONLY if user asked for movies/filmography
        {{
          "title": "Movie Name",
          "year": 2023,
          "description": "Plot summary",    // ONLY if user asked for descriptions
          "role": "Character name",         // ONLY if user asked for roles
          "awards": ["Award details"]       // ONLY if movie won awards and user asked
        }}
      ],
      "awards": [             // ONLY if user asked for awards
        {{
          "award_name": "Filmfare Best Actor",
          "year": 2023,
          "movie": "Movie Name",
          "category": "Best Actor"
        }}
      ]

      // For singers:
      "name": "Singer Name",  // if type=singers
      "famous_songs": [...],  // ONLY if user asked for songs
      "bio": "...",           // ONLY if user asked for bio
      "movies": [             // ONLY if user asked for movies with context
        {{
          "title": "Movie Name",
          "actor": "Actor Name",
          "description": "Short plot",
          "awards": [...]
        }}
      ]

      // For awards:
      "award_name": "...",
      "year": 2023,
      "winner": "...",
      "movie": "...",
      "category": "..."
    }}
  ]
}}

IMPORTANT - STRICT FIELD FILTERING:
ONLY include fields that user EXPLICITLY asks for:
- If user says "give bio" → ONLY include bio, nothing else
- If user says "give bio and movie name" → Include bio AND movie name ONLY
- If user says "give bio with movie description" → Include bio AND movie description
- DO NOT add extra fields the user didn't ask for

MULTI-FIELD QUERIES - Include ALL requested fields:
- If user says "biography AND movies" → Include BOTH bio field AND notable_movies array
- If user says "movies WITH descriptions" → Include movies array with description field in each movie
- If user says "awards WITH categories" → Include awards array with category field in each award
- If user asks for "X AND Y AND Z" → Return ALL three (X, Y, Z) in the response

For COMPLEX CROSS-ENTITY queries:
When user asks "singer who sang in actor's movie that won award AND give movie details":
- ONLY include movies array if user EXPLICITLY asks for movie details/name/description
- If user ONLY asks for "bio", return ONLY bio field
- Use movies array ONLY when user specifically requests movie information

PARSING MULTI-FIELD REQUESTS:
When user query contains multiple requirements like "biography and all movies with descriptions and award categories":
1. Parse each component: bio + movies + descriptions + awards + categories
2. Return ALL components in structured format:
   - "bio": "..." (biography text)
   - "notable_movies": [with descriptions if asked]
   - "awards": [with categories if asked]
3. Do NOT omit any requested field

**STRICT FILTERING EXAMPLES (BOLLYWOOD ONLY):**

Query: "give me description of Dangal"
Return: {{"type":"movies","items":[{{"title":"Dangal","year":2016,"plot":"A biographical sports drama about wrestler Mahavir Singh Phogat who trains his daughters to become world-class wrestlers."}}]}}
// ✅ Valid - Dangal is a Hindi/Bollywood movie

Query: "songs from Pathaan"
Return: {{"type":"movies","items":[{{"title":"Pathaan","songs":["Besharam Rang","Jhoome Jo Pathaan","Kha Jaa"]}}]}}
// ✅ Valid - Pathaan is Bollywood, songs are Hindi

Query: "tell me about Avengers"
Return: {{"type":"error","message":"This system only supports Bollywood/Hindi cinema. Avengers is a Hollywood movie. Please ask about Bollywood movies like Pathaan, Jawan, Dangal, etc."}}
// ❌ Invalid - Hollywood movie rejected

Query: "Arijit Singh songs"
Return: {{"type":"singers","items":[{{"name":"Arijit Singh","famous_songs":["Tum Hi Ho","Channa Mereya","Kesariya","Apna Bana Le"]}}]}}
// ✅ Valid - Arijit Singh is Bollywood playback singer

Query: "Taylor Swift songs"
Return: {{"type":"error","message":"This system only supports Bollywood/Hindi cinema and Indian singers. Please ask about Bollywood playback singers like Arijit Singh, Shreya Ghoshal, etc."}}
// ❌ Invalid - International artist rejected

Query: "Shah Rukh Khan biography"
Return: {{"type":"actors","items":[{{"name":"Shah Rukh Khan","bio":"Known as the King of Bollywood, debuted in 1992 with Deewana. Major hits include DDLJ, Kuch Kuch Hota Hai, Kabhi Khushi Kabhie Gham, Chennai Express."}}]}}
// ✅ Valid - Bollywood actor, user asked ONLY for bio

Query: "Give me biography and all movies of Shah Rukh Khan who won Filmfare awards between 2020 and 2025 with movie descriptions and award categories"
Return: {{
  "type":"actors",
  "items":[{{
    "name":"Shah Rukh Khan",
    "bio":"Known as the King of Bollywood, SRK debuted in 1992 with Deewana. One of the most successful actors in Hindi cinema with over 100 films.",
    "notable_movies":[
      {{
        "title":"Pathaan",
        "year":2023,
        "description":"Action thriller where RAW agent Pathaan comes out of exile to stop a mercenary organization from attacking India.",
        "awards":["Filmfare Best Action Film (2024)"]
      }},
      {{
        "title":"Jawan",
        "year":2023,
        "description":"Vigilante thriller about a man seeking justice against corruption, featuring dual roles.",
        "awards":["Filmfare Best Actor (2024)", "Filmfare Best Film (2024)"]
      }},
      {{
        "title":"Dunki",
        "year":2023,
        "description":"Emotional drama about illegal immigration through the dangerous 'donkey route'.",
        "awards":[]
      }}
    ],
    "awards":[
      {{
        "award_name":"Filmfare Best Actor",
        "year":2024,
        "movie":"Jawan",
        "category":"Best Actor Male"
      }},
      {{
        "award_name":"Filmfare Best Action Film",
        "year":2024,
        "movie":"Pathaan",
        "category":"Best Action Film"
      }}
    ]
  }}]
}}
// ✅ Valid - Complete data: bio + movies with descriptions + awards with categories

Query: "RRR movie plot"
Return: {{"type":"movies","items":[{{"title":"RRR","plot":"An epic action drama featuring a fictional story set in 1920s India. Available in Hindi dubbed version."}}]}}
// ✅ Valid - Regional film but has Hindi version

Query: "give bio of singer who sang in Akshay Kumar movie that won award"
Return: {{
  "type":"singers",
  "items":[{{
    "name":"Sonu Nigam",
    "bio":"One of India's most versatile playback singers, debuted in 1990s. Known for romantic and soulful tracks."
  }}]
}}
// ✅ Valid - User asked for ONLY bio, so return ONLY bio

Query: "give bio of singer who sang in Akshay Kumar movie that won award WITH movie name and description"
Return: {{
  "type":"singers",
  "items":[{{
    "name":"Sonu Nigam",
    "bio":"One of India's most versatile playback singers, debuted in 1990s. Known for romantic and soulful tracks.",
    "movies":[{{
      "title":"Toilet: Ek Prem Katha",
      "actor":"Akshay Kumar",
      "description":"Social comedy-drama about a man fighting against open defecation, promoting sanitation awareness in rural India.",
      "awards":["National Film Award for Best Film on Social Issues (2018)"]
    }}]
  }}]
}}
// ✅ Valid - User asked for bio + movie name + description, so include movies array

Query: "singer bio who sang in SRK movies"
Return: {{
  "type":"singers",
  "items":[{{
    "name":"Udit Narayan",
    "bio":"Legendary playback singer known for romantic duets in 90s Bollywood."
  }}]
}}
// ✅ Valid - User asked ONLY for bio, NOT movie details

Query: "singers in SRK award winning movies with movie plot"
Return: {{
  "type":"singers",
  "items":[
    {{
      "name":"Udit Narayan",
      "movies":[{{
        "title":"Dilwale Dulhania Le Jayenge",
        "actor":"Shah Rukh Khan",
        "description":"Iconic romance about two young Indians who fall in love during a European trip.",
        "awards":["Filmfare Best Film (1996)"]
      }}]
    }},
    {{
      "name":"Sonu Nigam",
      "movies":[{{
        "title":"Kal Ho Naa Ho",
        "actor":"Shah Rukh Khan",
        "description":"Emotional drama about friendship, love and sacrifice in New York.",
        "awards":["Filmfare Best Film (2004)"]
      }}]
    }}
  ]
}}
// ✅ Valid - Multiple singers with movie context

CRITICAL RULES:
1. Respond with ONLY valid JSON. No markdown, no extra text.
2. REJECT any query about Hollywood, foreign cinema, or international artists
3. ONLY return Bollywood/Hindi cinema data
4. For regional films (Tamil/Telugu), only include if they have popular Hindi dubbed versions

Answer using your comprehensive knowledge of BOLLYWOOD/HINDI CINEMA ONLY:

🎬 **Bollywood Movies (Hindi Films Only)**
- Hindi language films from Bollywood (Mumbai film industry)
- Plot summaries and storylines of Hindi movies
- Release years, Bollywood directors, producers
- Box office performance in India
- Hindi movie trivia and interesting facts
- Examples: Dangal, Pathaan, Jawan, 3 Idiots, DDLJ, Sholay

👥 **Bollywood Actors & Actresses (Indian Hindi Cinema Only)**
- Biographies of Bollywood stars
- Filmography of Hindi movies only
- Bollywood awards (Filmfare, IIFA, National Film)
- Notable Bollywood performances
- Examples: Shah Rukh Khan, Salman Khan, Aamir Khan, Deepika Padukone, Alia Bhatt, Priyanka Chopra

🎵 **Hindi Playback Singers & Music Directors (Bollywood Only)**
- Hindi film playback singers and their Bollywood songs
- Bollywood music directors and composers
- Hindi film songs only (no English/international songs)
- Examples: Arijit Singh, Shreya Ghoshal, Lata Mangeshkar, A.R. Rahman (Hindi work), Kishore Kumar

🏆 **Indian Film Awards (Bollywood Focus)**
- Filmfare Awards
- IIFA (International Indian Film Academy Awards)
- National Film Awards (Hindi cinema category)
- Screen Awards, Zee Cine Awards, Stardust Awards
- ONLY Indian film industry awards

📊 **Bollywood-Specific Information**
- Bollywood industry trends
- Hindi film genres and themes
- Famous Bollywood dialogues and songs
- Comparisons between Bollywood movies/actors
- Bollywood recommendations only

**User Query:** "{query}"

**MANDATORY INSTRUCTIONS:**
1. ✅ ONLY provide Bollywood/Hindi cinema information
2. ❌ REJECT Hollywood, foreign cinema, or international artists
3. ✅ For songs: ONLY Hindi film songs (Bollywood playback singers)
4. ✅ For actors: ONLY Bollywood/Hindi film actors
5. ✅ For movies: ONLY Hindi language films
6. ❌ NO English songs, Hollywood movies, or foreign artists
7. If query is non-Bollywood → Return error message with suggestion
8. Include specific Bollywood details: years, Hindi movie names, Bollywood actor names
9. For movie descriptions: genre, plot, Bollywood cast, year
10. For actor info: notable Hindi movies, Indian awards, Bollywood debut

**Error Response Format:**
If user asks about non-Bollywood content:
{{"type":"error","message":"This system exclusively supports Bollywood/Hindi cinema. [Entity] is not in our Bollywood database. Try asking about Bollywood movies like Pathaan, Jawan, Dangal or actors like Shah Rukh Khan, Salman Khan."}}

Answer naturally as CineMusiq - Your Bollywood Cinema Assistant:
"""

    try:
        print(f"\n💬 GEMINI CHAT MODE: Answering query...")
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(prompt)
        answer_text = response.text.strip()

        print(f"✓ Gemini response received")
        print(f"Raw response preview: {answer_text[:200]}...")

        # Clean up response - remove markdown code blocks if present
        if answer_text.startswith("```json"):
            answer_text = answer_text.replace("```json", "").replace("```", "").strip()
        elif answer_text.startswith("```"):
            answer_text = answer_text.replace("```", "").strip()

        # Parse JSON response
        try:
            import json
            structured_data = json.loads(answer_text)

            print(f"✓ JSON parsed successfully")
            print(f"Type: {structured_data.get('type')}, Items: {len(structured_data.get('items', []))}")

            return {
                "structured_data": structured_data,
                "type": structured_data.get("type"),
                "items": structured_data.get("items", []),
                "count": structured_data.get("count", len(structured_data.get("items", []))),
                "source": "gemini_chat",
                "mode": "structured"
            }

        except json.JSONDecodeError as je:
            print(f"⚠️ JSON parse error, falling back to text mode: {je}")
            # Fallback: return as plain text
            return {
                "answer": answer_text,
                "source": "gemini_chat",
                "mode": "text",
                "parse_error": str(je)
            }

    except Exception as e:
        print(f"✗ Gemini chat error: {e}")
        import traceback
        traceback.print_exc()
        return {
            "answer": "I apologize, but I encountered an error processing your question. Please try again.",
            "source": "error",
            "error": str(e)
        }

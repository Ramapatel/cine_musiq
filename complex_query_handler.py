"""
Complex Query Handler Module
Handles multi-constraint queries that require advanced SQL joins and aggregations
Example: "songs of actors who worked in both drama and action movies in 2022 and got awards in 2022"
"""

import mysql.connector
from typing import Dict, List, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()


class ComplexQueryHandler:
    """
    Handles complex multi-constraint queries that standard federation cannot handle
    """

    def __init__(self):
        self.moviedb_config = {
            "host": os.getenv("MOVIEDB_HOST"),
            "user": os.getenv("MOVIEDB_USER"),
            "password": os.getenv("MOVIEDB_PASS"),
            "database": os.getenv("MOVIEDB_NAME"),
        }

        self.musicdb_config = {
            "host": os.getenv("MUSICDB_HOST"),
            "user": os.getenv("MUSICDB_USER"),
            "password": os.getenv("MUSICDB_PASS"),
            "database": os.getenv("MUSICDB_NAME"),
        }

    def get_actors_in_multiple_genres_with_awards(
        self,
        genres: List[str],
        release_year: Optional[int] = None,
        award_year: Optional[int] = None,
        include_songs: bool = False
    ) -> Dict[str, Any]:
        """
        Find actors who:
        1. Worked in ALL specified genres (e.g., both drama AND action)
        2. Received awards (optionally in specific year)
        3. Optionally filter by movie release year
        4. Optionally include songs from their movies

        Example Query: "songs of actors who worked in both drama and action in 2022 and got awards in 2022"

        Returns:
            Dict containing actors, their movies, and optionally songs
        """
        print(f"\n{'='*80}")
        print(f"COMPLEX QUERY: Multi-Genre + Awards Analysis")
        print(f"{'='*80}")
        print(f"Genres Required: {', '.join(genres)}")
        print(f"Release Year Filter: {release_year if release_year else 'Any'}")
        print(f"Award Year Filter: {award_year if award_year else 'Any'}")
        print(f"Include Songs: {include_songs}")

        try:
            conn = mysql.connector.connect(**self.moviedb_config)
            cur = conn.cursor(dictionary=True)

            # Build the complex SQL query
            # Step 1: Find actors who worked in ALL specified genres
            genre_conditions = []
            params = []

            for genre in genres:
                params.append(f"%{genre}%")

            # SQL to find actors in multiple genres
            sql = """
            SELECT
                a.actor_id,
                a.name AS actor_name,
                COUNT(DISTINCT mg.genre) as genre_count,
                GROUP_CONCAT(DISTINCT mg.genre) as genres_worked_in
            FROM artists a
            JOIN movie_cast mc ON a.actor_id = mc.actor_id
            JOIN movies m ON mc.movie_id = m.movie_id
            JOIN movie_genres mg ON m.movie_id = mg.movie_id
            WHERE 1=1
            """

            # Add release year filter if specified
            if release_year:
                sql += " AND m.release_year = %s"
                params.append(release_year)

            # Add genre filtering - must have worked in all specified genres
            genre_placeholders = ' OR '.join(['mg.genre LIKE %s'] * len(genres))
            sql += f" AND ({genre_placeholders})"

            sql += """
            GROUP BY a.actor_id, a.name
            HAVING genre_count >= %s
            """
            params.append(len(genres))

            print(f"\n[SQL Query 1: Finding actors in {len(genres)} genres]")
            print(f"Params: {params}")

            cur.execute(sql, params)
            actors_in_genres = cur.fetchall()

            print(f"✓ Found {len(actors_in_genres)} actors who worked in {len(genres)} or more genres")

            if not actors_in_genres:
                return {
                    "success": False,
                    "message": f"No actors found who worked in all genres: {', '.join(genres)}",
                    "actors": []
                }

            # Step 2: Filter actors who also received awards
            actor_ids = [str(a['actor_id']) for a in actors_in_genres]
            actor_ids_str = ','.join(actor_ids)

            award_sql = """
            SELECT
                aw.actor_id,
                a.name AS actor_name,
                COUNT(DISTINCT aw.award_id) as award_count,
                GROUP_CONCAT(DISTINCT CONCAT(aw.award_name, ' (', aw.year_won, ')') SEPARATOR '; ') as awards_list
            FROM awards aw
            JOIN artists a ON aw.actor_id = a.actor_id
            WHERE aw.actor_id IN ({})
            """.format(actor_ids_str)

            award_params = []
            if award_year:
                award_sql += " AND aw.year_won = %s"
                award_params.append(award_year)

            award_sql += " GROUP BY aw.actor_id, a.name"

            print(f"\n[SQL Query 2: Finding awards for {len(actor_ids)} actors]")
            cur.execute(award_sql, award_params)
            actors_with_awards = cur.fetchall()

            print(f"✓ Found {len(actors_with_awards)} actors with awards")

            if not actors_with_awards:
                return {
                    "success": False,
                    "message": f"No actors found who worked in specified genres AND received awards",
                    "actors": []
                }

            # Step 3: Get detailed movie information for these actors
            award_actor_ids = [str(a['actor_id']) for a in actors_with_awards]
            award_actor_ids_str = ','.join(award_actor_ids)

            movie_sql = """
            SELECT
                a.actor_id,
                a.name AS actor_name,
                m.movie_id,
                m.title AS movie_title,
                m.release_year,
                m.director,
                GROUP_CONCAT(DISTINCT mg.genre) as genres
            FROM artists a
            JOIN movie_cast mc ON a.actor_id = mc.actor_id
            JOIN movies m ON mc.movie_id = m.movie_id
            LEFT JOIN movie_genres mg ON m.movie_id = mg.movie_id
            WHERE a.actor_id IN ({})
            """.format(award_actor_ids_str)

            movie_params = []
            if release_year:
                movie_sql += " AND m.release_year = %s"
                movie_params.append(release_year)

            genre_conditions_for_movies = ' OR '.join(['mg.genre LIKE %s'] * len(genres))
            for genre in genres:
                movie_params.append(f"%{genre}%")

            movie_sql += f" AND ({genre_conditions_for_movies})"
            movie_sql += " GROUP BY a.actor_id, a.name, m.movie_id, m.title, m.release_year, m.director"
            movie_sql += " ORDER BY a.name, m.release_year DESC"

            print(f"\n[SQL Query 3: Getting movie details]")
            cur.execute(movie_sql, movie_params)
            movies_data = cur.fetchall()

            print(f"✓ Found {len(movies_data)} movies matching criteria")

            # Step 4: Organize data by actor
            results = {}
            for award_actor in actors_with_awards:
                actor_id = award_actor['actor_id']
                results[actor_id] = {
                    "actor_id": actor_id,
                    "actor_name": award_actor['actor_name'],
                    "award_count": award_actor['award_count'],
                    "awards": award_actor['awards_list'],
                    "movies": []
                }

            for movie in movies_data:
                actor_id = movie['actor_id']
                if actor_id in results:
                    results[actor_id]['movies'].append({
                        "movie_id": movie['movie_id'],
                        "movie_title": movie['movie_title'],
                        "release_year": movie['release_year'],
                        "director": movie['director'],
                        "genres": movie['genres']
                    })

            # Step 5: Get songs if requested
            if include_songs and movies_data:
                print(f"\n[SQL Query 4: Fetching songs from MusicDB]")

                movie_titles = list(set([m['movie_title'] for m in movies_data]))

                music_conn = mysql.connector.connect(**self.musicdb_config)
                music_cur = music_conn.cursor(dictionary=True)

                placeholders = ','.join(['%s'] * len(movie_titles))
                song_sql = f"""
                SELECT
                    movie_title,
                    song_title,
                    singer,
                    composer,
                    lyricist,
                    duration
                FROM songs
                WHERE movie_title IN ({placeholders})
                ORDER BY movie_title, song_title
                """

                music_cur.execute(song_sql, movie_titles)
                songs_data = music_cur.fetchall()

                print(f"✓ Found {len(songs_data)} songs from {len(movie_titles)} movies")

                # Organize songs by movie
                songs_by_movie = {}
                for song in songs_data:
                    movie_title = song['movie_title']
                    if movie_title not in songs_by_movie:
                        songs_by_movie[movie_title] = []
                    songs_by_movie[movie_title].append(song)

                # Add songs to results
                for actor_id, actor_data in results.items():
                    for movie in actor_data['movies']:
                        movie_title = movie['movie_title']
                        if movie_title in songs_by_movie:
                            movie['songs'] = songs_by_movie[movie_title]
                        else:
                            movie['songs'] = []

                music_cur.close()
                music_conn.close()

            cur.close()
            conn.close()

            # Convert results dict to list
            final_results = list(results.values())

            # Generate summary
            total_songs = 0
            total_movies = 0
            if include_songs:
                for actor in final_results:
                    for movie in actor['movies']:
                        total_movies += 1
                        total_songs += len(movie.get('songs', []))

            print(f"\n{'='*80}")
            print(f"RESULTS SUMMARY:")
            print(f"  Actors Found: {len(final_results)}")
            print(f"  Total Movies: {sum(len(a['movies']) for a in final_results)}")
            if include_songs:
                print(f"  Total Songs: {total_songs}")
            print(f"{'='*80}\n")

            return {
                "success": True,
                "query_type": "multi_genre_with_awards",
                "filters": {
                    "genres": genres,
                    "release_year": release_year,
                    "award_year": award_year
                },
                "total_actors": len(final_results),
                "total_movies": sum(len(a['movies']) for a in final_results),
                "total_songs": total_songs if include_songs else 0,
                "actors": final_results
            }

        except Exception as e:
            print(f"✗ Error executing complex query: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e),
                "actors": []
            }

    def get_all_songs_from_actors_matching_criteria(
        self,
        genres: List[str],
        release_year: Optional[int] = None,
        award_year: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Simplified method to get just the songs without full actor details.

        Example: "give me all song names of actors who worked in both drama and action in 2022 and got awards in 2022"

        Returns: List of songs with movie and actor information
        """
        print(f"\n{'='*80}")
        print(f"SONG-FOCUSED QUERY: Songs from actors in multiple genres with awards")
        print(f"{'='*80}")

        # First get actors matching criteria (with songs)
        result = self.get_actors_in_multiple_genres_with_awards(
            genres=genres,
            release_year=release_year,
            award_year=award_year,
            include_songs=True
        )

        if not result.get('success'):
            return result

        # Extract all songs from the result
        all_songs = []
        for actor in result.get('actors', []):
            for movie in actor.get('movies', []):
                for song in movie.get('songs', []):
                    all_songs.append({
                        "song_title": song['song_title'],
                        "movie_title": movie['movie_title'],
                        "actor_name": actor['actor_name'],
                        "release_year": movie['release_year'],
                        "singer": song['singer'],
                        "composer": song['composer'],
                        "lyricist": song.get('lyricist'),
                        "duration": song.get('duration')
                    })

        print(f"\n✓ Extracted {len(all_songs)} unique songs")

        return {
            "success": True,
            "query_type": "songs_only",
            "filters": result['filters'],
            "total_songs": len(all_songs),
            "songs": all_songs
        }


def test_complex_query():
    """
    Test function for the user's query:
    "give me all song names of actors who worked in both drama and action movies in 2022 and got awards in 2022"
    """
    handler = ComplexQueryHandler()

    print("\n" + "="*100)
    print("TESTING COMPLEX QUERY")
    print("="*100)
    print("Query: 'Give me all song names of actors who worked in both drama and action movies")
    print("       in 2022 and got awards in 2022'")
    print("="*100)

    result = handler.get_all_songs_from_actors_matching_criteria(
        genres=["Drama", "Action"],  # Both genres required
        release_year=2022,            # Movies from 2022
        award_year=2022               # Awards won in 2022
    )

    if result.get('success'):
        print(f"\n✅ QUERY SUCCESSFUL!")
        print(f"Found {result['total_songs']} songs matching criteria")
        print(f"\nSample Songs:")
        for i, song in enumerate(result['songs'][:10], 1):  # Show first 10
            print(f"  {i}. {song['song_title']} - {song['movie_title']} ({song['actor_name']})")

        if len(result['songs']) > 10:
            print(f"  ... and {len(result['songs']) - 10} more songs")
    else:
        print(f"\n❌ QUERY FAILED: {result.get('message', result.get('error'))}")

    return result


if __name__ == "__main__":
    test_complex_query()

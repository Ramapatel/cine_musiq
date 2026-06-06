"""
Query Federation Module for CineMusiq
Demonstrates federated query execution across multiple distributed databases
"""

import mysql.connector
import pymongo
from typing import Dict, List, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class QueryFederator:
    """
    Handles query federation across MovieDB, MusicDB, and MongoDB
    Each database is hosted on different IPs for distributed architecture
    """

    def __init__(self):
        # Database 1: MovieDB (IP: 192.168.52.103)
        self.moviedb_config = {
            "host": os.getenv("MOVIEDB_HOST"),
            "user": os.getenv("MOVIEDB_USER"),
            "password": os.getenv("MOVIEDB_PASS"),
            "database": os.getenv("MOVIEDB_NAME"),
        }

        # Database 2: MusicDB (IP: 192.168.52.131)
        self.musicdb_config = {
            "host": os.getenv("MUSICDB_HOST"),
            "user": os.getenv("MUSICDB_USER"),
            "password": os.getenv("MUSICDB_PASS"),
            "database": os.getenv("MUSICDB_NAME"),
        }

        # Database 3: MongoDB (Cloud Atlas)
        self.mongo_uri = os.getenv("MONGO_URI")
        self.mongo_client = pymongo.MongoClient(self.mongo_uri)
        self.mongo_db = self.mongo_client[os.getenv("MONGO_DB_NAME")]
        self.mongo_collection = self.mongo_db[os.getenv("MONGO_COLLECTION")]

    def federate_movie_query(self, parsed_query: Dict[str, Any]) -> Dict[str, Any]:
        """
        Task 2(a): Query Federation
        Federates decomposed query to MovieDB on separate IP
        """
        results = {
            "source": "MovieDB",
            "ip": self.moviedb_config["host"],
            "data": []
        }

        try:
            conn = mysql.connector.connect(**self.moviedb_config)
            cur = conn.cursor(dictionary=True)

            # Build federated SQL query based on decomposed natural language query
            actor_name = parsed_query.get("actor_name")
            movie_title = parsed_query.get("movie_title")
            release_year = parsed_query.get("release_year")
            genre = parsed_query.get("genre")

            # Dynamic SQL construction based on query decomposition
            sql = """
                SELECT
                    m.movie_id,
                    m.title AS movie_title,
                    m.release_year,
                    m.director,
                    m.duration,
                    g.genre,
                    l.city,
                    l.state,
                    a.actor_id,
                    a.name AS actor_name
                FROM movies m
                LEFT JOIN movie_cast c ON m.movie_id = c.movie_id
                LEFT JOIN artists a ON c.actor_id = a.actor_id
                LEFT JOIN movie_genres g ON m.movie_id = g.movie_id
                LEFT JOIN movie_shooting_locations l ON m.movie_id = l.movie_id
                WHERE 1=1
            """
            params = []

            if movie_title:
                sql += " AND m.title LIKE %s"
                params.append(f"%{movie_title}%")

            if actor_name:
                sql += " AND a.name LIKE %s"
                params.append(f"%{actor_name}%")

            if release_year:
                sql += " AND m.release_year = %s"
                params.append(release_year)

            if genre:
                sql += " AND g.genre LIKE %s"
                params.append(f"%{genre}%")

            cur.execute(sql, params)
            raw_results = cur.fetchall()

            # Group results by movie
            grouped = {}
            for row in raw_results:
                title = row["movie_title"]
                if title not in grouped:
                    grouped[title] = {
                        "movie_id": row["movie_id"],
                        "movie_title": title,
                        "release_year": row["release_year"],
                        "director": row["director"],
                        "duration": row["duration"],
                        "genre": row["genre"],
                        "locations": [],
                        "actors": []
                    }
                if row["city"]:
                    location = f"{row['city']}, {row['state']}"
                    if location not in grouped[title]["locations"]:
                        grouped[title]["locations"].append(location)
                if row["actor_name"]:
                    if row["actor_name"] not in grouped[title]["actors"]:
                        grouped[title]["actors"].append(row["actor_name"])

            results["data"] = list(grouped.values())
            results["query_executed"] = sql
            results["query_params"] = params

            cur.close()
            conn.close()

        except Exception as e:
            results["error"] = str(e)

        return results

    def federate_music_query(self, movie_titles: List[str]) -> Dict[str, Any]:
        """
        Task 2(a): Query Federation
        Federates music query to MusicDB on separate IP
        """
        results = {
            "source": "MusicDB",
            "ip": self.musicdb_config["host"],
            "data": []
        }

        try:
            if not movie_titles:
                return results

            conn = mysql.connector.connect(**self.musicdb_config)
            cur = conn.cursor(dictionary=True)

            # Federated SQL query to music database
            placeholders = ','.join(['%s'] * len(movie_titles))
            sql = f"""
                SELECT
                    song_id,
                    song_title,
                    singer,
                    composer,
                    lyricist,
                    movie_title,
                    duration
                FROM songs
                WHERE movie_title IN ({placeholders})
            """

            cur.execute(sql, movie_titles)
            results["data"] = cur.fetchall()
            results["query_executed"] = sql
            results["query_params"] = movie_titles

            cur.close()
            conn.close()

        except Exception as e:
            results["error"] = str(e)

        return results

    def federate_mongo_query(self, movie_titles: List[str]) -> Dict[str, Any]:
        """
        Task 2(a): Query Federation
        Federates query to MongoDB Atlas (cloud-based, different IP)
        """
        results = {
            "source": "MongoDB",
            "ip": "Cloud Atlas Cluster",
            "data": []
        }

        try:
            if not movie_titles:
                return results

            # NoSQL query to MongoDB
            query = {"title": {"$in": movie_titles}}
            projection = {"_id": 0, "title": 1, "watch_links": 1, "rating": 1, "reviews": 1}

            results["data"] = list(self.mongo_collection.find(query, projection))
            results["query_executed"] = str(query)
            results["projection"] = str(projection)

        except Exception as e:
            results["error"] = str(e)

        return results

    def execute_federated_query(self, parsed_query: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main federated query execution
        Coordinates queries across all three distributed databases
        """
        print(f"\n{'='*60}")
        print(f"TASK 2(a): FEDERATED QUERY EXECUTION")
        print(f"{'='*60}")
        print(f"Decomposed Query: {parsed_query}")
        print(f"\nFederating to multiple database instances on different IPs...")

        # Step 1: Query MovieDB
        print(f"\n[1] Querying MovieDB @ {self.moviedb_config['host']}...")
        movie_results = self.federate_movie_query(parsed_query)

        # Step 2: Query MusicDB
        movie_titles = [m["movie_title"] for m in movie_results.get("data", [])]
        print(f"[2] Querying MusicDB @ {self.musicdb_config['host']}...")
        music_results = self.federate_music_query(movie_titles)

        # Step 3: Query MongoDB
        print(f"[3] Querying MongoDB @ Cloud Atlas...")
        mongo_results = self.federate_mongo_query(movie_titles)

        return {
            "moviedb_results": movie_results,
            "musicdb_results": music_results,
            "mongodb_results": mongo_results
        }

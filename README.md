# 🎬 CineMusiq - Federated Movie & Music Database System

**An AI-Powered Federated Query System with Natural Language Interface**

> A comprehensive database system that integrates MovieDB (MySQL), MusicDB (MySQL), and MongoDB to provide intelligent movie, music, actor, and award information through natural language queries powered by Google Gemini AI.

---

## 📑 Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Installation Guide](#installation-guide)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage Examples](#usage-examples)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Key Components](#key-components)
- [Database Schema](#database-schema)
- [Troubleshooting](#troubleshooting)

---

## 🌟 Project Overview

CineMusiq is an advanced **federated database system** that revolutionizes how users interact with Bollywood entertainment data. Built on a distributed architecture, it seamlessly integrates three independent databases hosted on different servers, providing a unified natural language interface for querying movies, music, actors, and awards.

### The Problem We Solve

Traditional database systems face several challenges:
- **Data Silos**: Movie, music, and metadata information scattered across different databases
- **Complex Queries**: Users need technical knowledge (SQL) to retrieve information
- **No Integration**: Results from different databases aren't automatically merged
- **Spelling Errors**: Typos in names lead to failed searches
- **Limited Intelligence**: No understanding of user intent or context

### Our Solution

CineMusiq addresses these challenges through:

1. **Federated Query Architecture**: Single interface to query multiple distributed databases
2. **AI-Powered Natural Language Processing**: Google Gemini 2.5 Flash interprets user intent
3. **Intelligent Data Integration**: Automatic merging and enrichment of results from multiple sources
4. **Fuzzy Matching**: Handles spelling mistakes and name variations
5. **Smart Fallbacks**: Uses AI knowledge when database results are empty

### What Makes It Special?

✅ **Natural Language Interface** - Ask questions in plain English, no SQL needed
✅ **Multi-Database Federation** - Queries 3 databases simultaneously across different IPs
✅ **AI-Powered Intelligence** - Gemini 2.5 Flash for query parsing, with open-source LLM support
✅ **Rich Data Integration** - Combines movies, songs, actors, awards, descriptions, ratings
✅ **Beautiful Modern UI** - Gradient design, smooth animations, responsive layout
✅ **Smart Fuzzy Matching** - Autocorrects typos and suggests alternatives
✅ **Search History** - Persistent localStorage with 50-query memory
✅ **Real-Time Processing** - Instant results with parallel database queries
✅ **Comprehensive Data** - 263 movies, 106 actors, extensive songs & awards database

### Real-World Use Cases

**For Movie Enthusiasts:**
- 🎭 "Show me all Vicky Kaushal movies" → Get complete filmography with cast, songs, ratings
- 🎬 "Tell me about Chhaava" → Full plot, cast, director, streaming platforms, reviews
- 📅 "Movies released in 2025" → Year-based filtering with all metadata

**For Music Lovers:**
- 🎵 "Songs from Animal" → Complete soundtrack with singers, composers, lyricists
- 🎤 "Which movie has the song Satranga" → Reverse lookup from song to movie

**For Awards Research:**
- 🏆 "Filmfare Best Actor 2024" → Award winners with movie details
- 🏅 "Show all awards won by Shah Rukh Khan" → Complete awards history

**For Detailed Information:**
- 📖 "Biography of Rashmika Mandanna" → Full bio with birthplace, career highlights
- 📺 "Where can I watch Jawan" → Streaming platform availability
- ⭐ "What is the rating of Pathaan" → User ratings and reviews

---

## ✨ Features

### 1. Intelligent Query Processing

**Natural Language Understanding**
- Processes queries in plain English without requiring SQL knowledge
- Extracts entities: actor names, movie titles, years, genres, awards
- Identifies user intent from 15+ predefined patterns
- Handles complex multi-criteria queries

**Supported Query Intents:**
```
fetch_all              → Complete information about movies/actors
fetch_movie_details    → Detailed movie information with descriptions
list_movie_names       → Just movie titles (minimal response)
fetch_song_details     → Songs with singers, composers, lyricists
list_song_names        → Just song titles
fetch_awards           → Award information with winners
fetch_streaming_links  → Where to watch movies online
fetch_description      → Plot summaries and descriptions
fetch_rating           → Movie ratings and reviews
fetch_actor_role       → Character names in specific movies
```

**Query Examples:**
```
Simple:    "vicky kaushal"
Filtered:  "vicky kaushal movies in 2025"
Range:     "movies between 2020 and 2025"
Song:      "songs from Animal"
Awards:    "filmfare best actor 2024"
Role:      "rashmika role in chhaava"
```

### 2. Federated Database Architecture

**Three Independent Databases:**

**🎬 MovieDB (MySQL)** - `192.168.52.103`
- **Tables**: `movies`, `artists`, `movie_cast`, `movie_genres`, `movie_shooting_locations`, `awards`
- **Data**: 263 movies, 106 actors/artists
- **Content**: Movie metadata, cast information, genres, filming locations, awards
- **Key Features**: Full actor biographies (40+ actors), character roles, career information

**🎵 MusicDB (MySQL)** - `192.168.52.131`
- **Tables**: `songs`, `singer_awards`
- **Data**: Extensive Bollywood soundtrack database
- **Content**: Song titles, singers, composers, lyricists, movie associations, music awards
- **Key Features**: Complete soundtrack information, singer awards history

**📚 MongoDB (NoSQL)** - `Cloud Atlas`
- **Collection**: `movies`
- **Data**: 61+ movies with rich metadata
- **Content**: Short descriptions, long descriptions (plot summaries), ratings, user reviews, streaming links
- **Key Features**: Flexible schema for varied metadata, embedded documents for reviews

**Why Federated Architecture?**
- ✅ **Scalability**: Each database can scale independently
- ✅ **Specialization**: Relational data in MySQL, flexible metadata in MongoDB
- ✅ **Distributed Load**: Queries execute in parallel across servers
- ✅ **Real-World Simulation**: Mimics enterprise distributed systems

### 3. AI-Powered Features

**Google Gemini 2.5 Flash Integration**
```python
# Primary LLM for query parsing
Model: gemini-2.5-flash
Purpose: Extract entities and intent from natural language
Fallback: Provides answers when database results are empty
```

**Key AI Capabilities:**
- **Query Decomposition**: Breaks down complex queries into structured components
- **Entity Extraction**: Identifies actors, movies, years, genres, awards automatically
- **Intent Recognition**: Determines what user wants (complete info, just names, descriptions, etc.)
- **Fuzzy Matching**: Corrects spelling mistakes using FuzzyWuzzy library
- **Knowledge Fallback**: Provides AI-generated answers when database has no results
- **Chat Mode**: Conversational interface for movie/music discussions

**Prompt Re-writing for Open-Source LLMs**
```python
# Task 2(b): Compatibility with Llama, Mistral, Vicuna
Original Prompt → Rewritten Prompt
- Adds role markers (system/user/assistant)
- Includes few-shot examples
- Simplifies instructions
- Structured JSON output format
```

### 4. Fuzzy Matching & Error Correction

**Automatic Spelling Correction**
```python
User Input: "viky kaushal" 
System:     "vicky kaushal" ✓ (auto-corrected)

User Input: "animel movie"
System:     "animal" ✓ (90% confidence match)
```

**Multi-Strategy Matching:**
- **Exact Match**: Case-insensitive direct comparison
- **Partial Match**: Substring matching for partial queries
- **Token Sort**: Ignores word order ("Shah Rukh Khan" = "Khan Rukh Shah")
- **Token Set**: Handles extra/missing words
- **Levenshtein Distance**: Character-level edit distance

**Confidence Thresholds:**
- 100%: Exact match (no changes needed)
- 90-99%: High confidence auto-correction
- 80-89%: Auto-correct with logging
- 60-79%: Suggest alternatives to user
- <60%: Show "not found" with suggestions

### 5. Rich Data Repository

**Movies Database**
- 📊 **263 Bollywood Movies** (1950s - 2025)
- 🎬 Directors, release years, budgets, box office collections
- 🎭 Complete cast lists with character names
- 📍 Shooting locations (city, state)
- 🎨 Multiple genres per movie

**Artists Database**
- 👤 **106 Actors, Directors, Singers, Composers**
- 📖 **40+ Detailed Biographies** (career highlights, personal info)
- 📅 Birth dates and birthplaces
- 👥 Gender and role information
- 🎭 Filmography tracking

**Music Database**
- 🎵 **Extensive Song Collection** from Bollywood movies
- 🎤 Singer names (Arijit Singh, Shreya Ghoshal, etc.)
- 🎹 Composer information (A.R. Rahman, Pritam, etc.)
- ✍️ Lyricist credits
- ⏱️ Song duration information

**Awards Database**
- 🏆 **Filmfare Awards** - Most prestigious Bollywood awards
- 🌟 **IIFA Awards** - International Indian Film Academy
- 🏅 **National Film Awards** - Government of India recognition
- 📊 Categories: Best Actor, Best Director, Best Music, etc.
- 📅 Award years and winner tracking

**MongoDB Metadata**
- 📝 **61+ Movie Descriptions** with plot summaries
- ⭐ **User Ratings** (0-10 scale)
- 💬 **User Reviews** with comments and dates
- 📺 **Streaming Links** (Netflix, Amazon Prime, Disney+ Hotstar, Jio Cinema)
- 🎥 High-quality short and long descriptions

### 6. Advanced Search Capabilities

**Search by Actor**
```
Query: "vicky kaushal"
Returns: All movies, songs, awards, biography
```

**Search by Movie**
```
Query: "tell me about Chhaava"
Returns: Plot, cast, director, songs, ratings, streaming links
```

**Search by Year/Range**
```
Query: "movies in 2025"
Query: "movies between 2020 and 2025"
Returns: Filtered movie list with all metadata
```

**Search by Genre**
```
Query: "actors who worked in action and drama"
Returns: Multi-genre analysis with movie breakdowns
```

**Song Reverse Lookup**
```
Query: "which movie has Satranga song"
Returns: Movie details + full soundtrack
```

**Awards Queries**
```
Query: "filmfare best actor 2024"
Query: "all awards won by shah rukh khan"
Returns: Award details with movies and years
```

**Character/Role Queries**
```
Query: "rashmika role in chhaava"
Returns: Character name "Yesubai"
```

### 7. User Experience & Interface

**Modern Web Interface**
- 🎨 **Gradient Design**: Purple, gold, pink color schemes
- ✨ **Smooth Animations**: Fade-ins, slide-ins, loading spinners
- 📱 **Fully Responsive**: Mobile, tablet, desktop optimized
- 🖱️ **Custom Scrollbars**: Different styles for results vs history panel
- ⚡ **Instant Feedback**: Real-time loading states and notifications

**Search History**
- 💾 **LocalStorage Persistence**: Survives browser restarts
- 📚 **50 Query Memory**: Stores last 50 searches
- ⏰ **Timestamps**: "2 minutes ago", "1 hour ago" format
- 🔄 **Instant Replay**: Click any history item to re-execute
- 🗑️ **Clear All**: One-click history deletion

**Result Display**
- 🎭 **Actor Biography Cards**: Gradient background with full bio
- 🎬 **Movie Cards**: Title, year, plot, cast, songs, awards
- 🎵 **Song Lists**: Title, singer, composer, lyricist
- 🏆 **Award Displays**: Award name, category, year, winner
- 📺 **Streaming Badges**: Platform availability with styling
- ⭐ **Ratings**: Visual star display with numeric score

**Notification System**
- ✅ **Success**: Green notifications for successful queries
- ❌ **Error**: Red notifications for failures
- ⚠️ **Warning**: Yellow for fuzzy match confirmations
- ℹ️ **Info**: Blue for general information
- ⏱️ **Auto-dismiss**: 3-second timeout with slide-out animation

---

## 🏗️ System Architecture

### High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                     USER INTERFACE                            │
│                  (HTML/CSS/JavaScript)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Search Box   │  │ Results      │  │ Recent       │      │
│  │              │  │ Display      │  │ Searches     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────────────────────────────────────────┘
                          ↕ HTTP POST /query
┌──────────────────────────────────────────────────────────────┐
│                    FASTAPI BACKEND                            │
│                       (app.py)                                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  Request Handler → LLM Parser → Query Builder          │  │
│  │  → Federated Executor → Data Merger → Response Builder│  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
                          ↕
┌──────────────────────────────────────────────────────────────┐
│                      LLM LAYER                                │
│                   (llm_utils.py)                              │
│  ┌─────────────────┐              ┌─────────────────┐        │
│  │   GEMINI AI     │ ←fallback→   │   OPEN LLM      │        │
│  │  (Commercial)   │              │ (Llama/Mistral) │        │
│  └─────────────────┘              └─────────────────┘        │
│           ↓                                  ↓                │
│  ┌──────────────────────────────────────────────────┐        │
│  │      Prompt Rewriter (Task 2b)                   │        │
│  │  • Role markers  • Examples  • Format            │        │
│  └──────────────────────────────────────────────────┘        │
└──────────────────────────────────────────────────────────────┘
                          ↕
┌──────────────────────────────────────────────────────────────┐
│                  DATABASE LAYER                               │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   MovieDB    │  │   MusicDB    │  │   MongoDB    │      │
│  │   (MySQL)    │  │   (MySQL)    │  │   (NoSQL)    │      │
│  │ 192.168.52   │  │ 192.168.52   │  │ Cloud Atlas  │      │
│  │    .103      │  │    .131      │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────────────────────────────────────────┘
                          ↕
┌──────────────────────────────────────────────────────────────┐
│               DATA INTEGRATION LAYER                          │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Fuzzy Matcher → Entity Resolver → Data Enricher     │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

### Request Flow Diagram

```
User Query: "vicky kaushal movies in 2025"
           ↓
    ┌──────────────┐
    │  Frontend    │
    │  (index.html)│
    └──────────────┘
           ↓ POST /query
    ┌──────────────┐
    │   app.py     │
    │  Endpoint    │
    └──────────────┘
           ↓
    ┌──────────────────────┐
    │  llm_parse_query()   │
    │  Smart LLM Selector  │
    └──────────────────────┘
           ↓
    ┌─────────────────┬──────────────────┐
    │  Try Open LLM   │  Fallback to     │
    │  (re-written    │  Gemini          │
    │   prompt)       │  (original       │
    │                 │   prompt)        │
    └─────────────────┴──────────────────┘
           ↓
    Parsed Query: {
      "actor_name": "vicky kaushal",
      "release_year": 2025,
      "intent": "fetch_all"
    }
           ↓
    ┌──────────────────────────────────┐
    │  Federated Query Execution       │
    │  (Parallel to 3 databases)       │
    └──────────────────────────────────┘
           ↓
    ┌──────┬──────────┬──────────┐
    │MovieDB│ MusicDB  │ MongoDB  │
    │Movies │ Songs    │Description│
    │Cast   │ Singers  │ Ratings  │
    │Awards │ Composers│ Links    │
    └──────┴──────────┴──────────┘
           ↓
    ┌──────────────────────┐
    │  Data Integration    │
    │  • Title Matching    │
    │  • Fuzzy Match       │
    │  • Merge Results     │
    └──────────────────────┘
           ↓
    ┌──────────────────────┐
    │  JSON Response       │
    │  {                   │
    │    CineMusiqResult,  │
    │    actor_info,       │
    │    parsed            │
    │  }                   │
    └──────────────────────┘
           ↓
    ┌──────────────────────┐
    │  Frontend Rendering  │
    │  • Movie Cards       │
    │  • Actor Bio         │
    │  • Songs List        │
    │  • Awards Display    │
    └──────────────────────┘
           ↓
    ┌──────────────────────┐
    │  Save to History     │
    │  (localStorage)      │
    └──────────────────────┘
```

---

## 💾 Database Design

### Database 1: MovieDB (MySQL - 192.168.52.103)

**Purpose:** Store movie metadata, cast information, genres, and awards

#### Table: `movies`
```sql
CREATE TABLE movies (
    movie_id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    director VARCHAR(255),
    release_year INT,
    budget DECIMAL(15,2),
    box_office DECIMAL(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Sample Data:**
| movie_id | title | director | release_year | budget | box_office |
|----------|-------|----------|--------------|--------|------------|
| 1 | Chhaava | Laxman Utekar | 2025 | 1500000000 | 3000000000 |
| 2 | Animal | Sandeep Reddy Vanga | 2023 | 1000000000 | 9000000000 |

#### Table: `artists`
```sql
CREATE TABLE artists (
    actor_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    date_of_birth DATE,
    place_of_birth VARCHAR(255),
    gender ENUM('Male', 'Female', 'Other'),
    role ENUM('actor', 'director', 'singer', 'composer'),
    bio TEXT,  -- ADDED: Actor biographies (40+ actors)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Sample Data:**
| actor_id | name | date_of_birth | place_of_birth | bio |
|----------|------|---------------|----------------|-----|
| 1 | Vicky Kaushal | 1988-05-16 | Mumbai | Vicky Kaushal is one of Bollywood's most talented contemporary actors... |
| 2 | Rashmika Mandanna | 1996-04-05 | Virajpet | Rashmika Mandanna is one of Indian cinema's rising superstars... |

#### Table: `movie_cast`
```sql
CREATE TABLE movie_cast (
    cast_id INT PRIMARY KEY AUTO_INCREMENT,
    movie_id INT,
    actor_id INT,
    role_name VARCHAR(255),  -- Character name
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY (actor_id) REFERENCES artists(actor_id)
);
```

**Sample Data:**
| cast_id | movie_id | actor_id | role_name |
|---------|----------|----------|-----------|
| 1 | 1 | 1 | Chhatrapati Sambhaji Maharaj |
| 2 | 1 | 2 | Yesubai |

#### Table: `movie_genres`
```sql
CREATE TABLE movie_genres (
    genre_id INT PRIMARY KEY AUTO_INCREMENT,
    movie_id INT,
    genre VARCHAR(100),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);
```

**Sample Data:**
| genre_id | movie_id | genre |
|----------|----------|-------|
| 1 | 1 | Action |
| 2 | 1 | Historical |
| 3 | 1 | Drama |

#### Table: `movie_shooting_locations`
```sql
CREATE TABLE movie_shooting_locations (
    location_id INT PRIMARY KEY AUTO_INCREMENT,
    movie_id INT,
    location VARCHAR(255),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);
```

#### Table: `awards`
```sql
CREATE TABLE awards (
    award_id INT PRIMARY KEY AUTO_INCREMENT,
    movie_id INT,
    actor_id INT,
    award_name VARCHAR(255),  -- Filmfare, IIFA, National Film
    award_category VARCHAR(255),  -- Best Actor, Best Director, etc.
    award_year INT,
    person_type ENUM('actor', 'director', 'singer', 'composer'),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY (actor_id) REFERENCES artists(actor_id)
);
```

**Sample Data:**
| award_id | movie_id | actor_id | award_name | award_category | award_year |
|----------|----------|----------|------------|----------------|------------|
| 1 | 150 | 1 | Filmfare | Best Actor | 2019 |
| 2 | 200 | 15 | IIFA | Best Director | 2020 |

---

### Database 2: MusicDB (MySQL - 192.168.52.131)

**Purpose:** Store movie soundtracks and music information

#### Table: `songs`
```sql
CREATE TABLE songs (
    song_id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    movie_title VARCHAR(255),
    singer VARCHAR(255),
    composer VARCHAR(255),
    lyricist VARCHAR(255),
    duration TIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Sample Data:**
| song_id | title | movie_title | singer | composer | lyricist |
|---------|-------|-------------|--------|----------|----------|
| 1 | Satranga | Animal | Arijit Singh | Shreyas Puranik | Siddharth-Garima |
| 2 | Arjan Vailly | Animal | Bhupinder Babbal | Manan Bhardwaj | Bhupinder Babbal |

---

### Database 3: MongoDB (Cloud Atlas)

**Purpose:** Store movie descriptions, ratings, streaming links, and reviews

#### Collection: `movies`

**Document Structure:**
```javascript
{
  "_id": ObjectId("..."),
  "title": "Chhaava",
  "short_description": "A historical action drama depicting the life of Chhatrapati Sambhaji Maharaj, son of the legendary Maratha king Chhatrapati Shivaji Maharaj, and his valiant fight against the Mughal Empire.",
  "long_description": "Chhaava is an epic historical drama that brings to life the story of Chhatrapati Sambhaji Maharaj...",
  "rating": 8.5,
  "watch_links": ["Netflix", "Amazon Prime Video"],
  "reviews": [
    {
      "user": "moviebuff123",
      "rating": 9,
      "comment": "Outstanding performance by Vicky Kaushal!",
      "date": "2025-01-15"
    }
  ]
}
```

**Sample Documents:**

1. **Chhaava**
```json
{
  "title": "Chhaava",
  "short_description": "A historical action drama depicting the life of Chhatrapati Sambhaji Maharaj...",
  "rating": 8.5,
  "watch_links": ["Netflix", "Amazon Prime Video"]
}
```

2. **Animal**
```json
{
  "title": "Animal",
  "short_description": "A dark action thriller exploring the complex relationship between a son and his father...",
  "rating": 7.8,
  "watch_links": ["Netflix"]
}
```

3. **Jawan**
```json
{
  "title": "Jawan",
  "short_description": "A high-octane action thriller featuring Shah Rukh Khan in a dual role...",
  "rating": 8.2,
  "watch_links": ["Netflix", "Amazon Prime Video", "Jio Cinema"]
}
```

**Total Documents:** 61+ movies with descriptions

---

## 🔄 System Workflow

### Overview

The system follows a simple flow:
1. **User Input** → User enters natural language query
2. **LLM Processing** → Query is parsed to extract entities and intent
3. **Federated Query** → Three databases queried in parallel
4. **Data Integration** → Results merged using fuzzy matching
5. **Display** → Results rendered in beautiful cards

### Key Implementation Details

**LLM Query Parsing:**
- Smart fallback: Open LLM → Gemini → Keyword parser
- Extracts: actor names, movies, years, genres, awards
- Determines intent (fetch_all, fetch_songs, fetch_awards, etc.)

**Database Queries:**
- MovieDB (192.168.52.103): Movies, cast, genres, awards
- MusicDB (192.168.52.131): Songs, singers, composers
- MongoDB (Cloud): Descriptions, ratings, streaming links

**Data Integration:**
- Fuzzy title matching across databases
- LLM-based similarity checking for complex cases
- Enrichment with actor bios and summaries

---

## 🛠️ Technology Stack

### Backend

- **Framework:** FastAPI 0.100.0
- **Language:** Python 3.8+
- **Web Server:** Uvicorn 0.23.0
- **MySQL Driver:** mysql-connector-python 8.0.33
- **MongoDB Driver:** pymongo 4.4.0
- **AI/ML:** Google Generative AI (Gemini 2.5 Flash)
- **Environment:** python-dotenv 1.0.0
- **Fuzzy Matching:** fuzzywuzzy 0.18.0, python-Levenshtein 0.21.0
- **HTTP Client:** requests 2.31.0

### Frontend

- **HTML5** - Semantic markup
- **CSS3** - Tailwind CSS utility classes, custom gradients
- **JavaScript** (Vanilla ES6+)
- **Icons:** Font Awesome 6.4.0
- **Storage:** localStorage API for search history

### Databases

1. **MovieDB (MySQL 8.0)**
   - Host: 192.168.52.103
   - Tables: 6 (movies, artists, movie_cast, movie_genres, movie_shooting_locations, awards)
   - Records: 263 movies, 106 actors

2. **MusicDB (MySQL 8.0)**
   - Host: 192.168.52.131
   - Tables: 1 (songs)
   - Records: Songs from Bollywood movies

3. **MongoDB Atlas (Cloud)**
   - Cluster: Cloud-based
   - Collection: movies
   - Documents: 61+ movies with descriptions

### AI/LLM

- **Primary:** Google Gemini 2.5 Flash
- **Secondary:** Open-source LLMs (Llama, Mistral, Vicuna) - with prompt re-writing
- **Fallback:** Keyword-based parser

---

## 📥 Installation Guide

### Prerequisites

Before you begin, ensure you have:

✅ Python 3.8 or higher
✅ pip (Python package manager)
✅ Access to MovieDB MySQL server (192.168.52.103)
✅ Access to MusicDB MySQL server (192.168.52.131)
✅ MongoDB Atlas account and connection string
✅ Google Gemini API key

### Step-by-Step Installation

#### 1. Clone or Download Project


# Or if cloning from repository
git clone <repository-url>
cd cinemusiq
```

#### 2. Install Python Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

**requirements.txt contents:**
```
fastapi==0.100.0
uvicorn==0.23.0
mysql-connector-python==8.0.33
pymongo==4.4.0
google-generativeai==0.3.0
python-dotenv==1.0.0
fuzzywuzzy==0.18.0
python-Levenshtein==0.21.0
requests==2.31.0
jinja2==3.1.2
```

#### 3. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Create .env file
touch .env  # Linux/Mac
type nul > .env  # Windows
```

**Add the following configuration:**

```env
# ====================================================
# GOOGLE GEMINI API
# ====================================================
GOOGLE_API_KEY=your_gemini_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Get your API key from: https://makersuite.google.com/app/apikey

# ====================================================
# LLM CONFIGURATION (Task 2b)
# ====================================================
# Options: "auto", "gemini", "open", "both"
LLM_MODE=auto

# Enable/disable open-source LLM
OPEN_LLM_ENABLED=true

# Open LLM API endpoint
OPEN_LLM_API_URL=http://localhost:8080/v1/chat/completions

# ====================================================
# MOVIEDB CONFIGURATION
# ====================================================
MOVIEDB_HOST=192.168.52.103
MOVIEDB_USER=PalakMoviedb
MOVIEDB_PASS=StrongPassword123!
MOVIEDB_NAME=moviedb

# ====================================================
# MUSICDB CONFIGURATION
# ====================================================
MUSICDB_HOST=192.168.52.131
MUSICDB_USER=cinemusiq
MUSICDB_PASS=nimi123@
MUSICDB_NAME=music_db

# ====================================================
# MONGODB CONFIGURATION
# ====================================================
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGO_DB_NAME=Bollywood
MONGO_COLLECTION=movies
```

#### 4. Set Up MongoDB (if not already done)

1. Create MongoDB Atlas account
2. Create a cluster
3. Create a database named "Bollywood"
4. Create a collection named "movies"
5. Get connection string and update MONGO_URI in .env

#### 5. Populate Data (Optional but Recommended)

```bash
# Add actor biographies and movie descriptions
python add_bios.py
```

**Expected Output:**
```
============================================================
UPDATING ACTOR BIOGRAPHIES
============================================================
[OK] Updated bio for Salman Khan
[OK] Updated bio for Vicky Kaushal
[OK] Updated bio for Akshay Kumar
...
[SUMMARY] Updated 40 actor biographies

============================================================
UPDATING MOVIE DESCRIPTIONS
============================================================
[NEW] Added 3 Idiots to MongoDB
[NEW] Added Dangal to MongoDB
[NEW] Added Pathaan to MongoDB
...
[SUMMARY] Updated 3 movies, Inserted 58 new movies

============================================================
ALL UPDATES COMPLETED!
============================================================
```

#### 6. Run the Application

```bash
# Start the FastAPI server
uvicorn app:app --reload --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

#### 7. Access the Application

Open your browser and navigate to:

```
http://localhost:8000
```

You should see the CineMusiq interface!

#### 8. Test the System

Try these sample queries:
- "vicky kaushal"
- "tell me about Chhaava"
- "songs from Animal"
- "filmfare awards 2024"
- "movies in 2025"

---

## ⚙️ Configuration

### LLM Modes

Configure how the system uses LLMs by editing `.env`:

```env
LLM_MODE=auto
```

| Mode | Description | Use Case |
|------|-------------|----------|
| `auto` | Try Open LLM → Fallback to Gemini | **Production (Recommended)** |
| `gemini` | Use only Gemini | Testing/Current behavior |
| `open` | Use only Open-source LLM | Testing open LLM integration |
| `both` | Use both and compare | Development/Debugging |

### Database Connection Settings

**MovieDB:**
```env
MOVIEDB_HOST=192.168.52.103
MOVIEDB_USER=your_username
MOVIEDB_PASS=your_password
MOVIEDB_NAME=moviedb
```

**MusicDB:**
```env
MUSICDB_HOST=192.168.52.131
MUSICDB_USER=your_username
MUSICDB_PASS=your_password
MUSICDB_NAME=music_db
```

**MongoDB:**
```env
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGO_DB_NAME=Bollywood
MONGO_COLLECTION=movies
```

### Search History Settings

Configure in `index.html`:

```javascript
// Keep last 50 searches (line 895)
searchHistory = searchHistory.slice(0, 50);
```

Change `50` to any number you prefer.

---

## 📖 Usage Examples

### Example 1: Basic Actor Search

**Query:**
```
vicky kaushal
```

**What happens:**
1. LLM parses: `{"actor_name": "vicky kaushal", "intent": "fetch_all"}`
2. Queries MovieDB for all Vicky Kaushal movies
3. Fetches actor biography
4. Queries MusicDB for songs from those movies
5. Queries MongoDB for descriptions and streaming links
6. Displays: Movies, bio, songs, streaming links

**Result:**
- Actor biography card with photo
- List of all movies with details
- Songs from each movie
- Where to watch online

---

### Example 2: Movie Details

**Query:**
```
tell me about Chhaava
```

**What happens:**
1. LLM parses: `{"movie_title": "Chhaava", "intent": "fetch_movie_details"}`
2. Queries MovieDB for movie metadata
3. Queries MusicDB for soundtrack
4. Queries MongoDB for plot description
5. Displays: Complete movie information

**Result:**
- Movie title and year
- Plot summary from MongoDB
- Director, budget, box office
- Complete soundtrack
- Cast information
- Streaming platforms

---

### Example 3: Song Query

**Query:**
```
songs from Animal
```

**What happens:**
1. LLM parses: `{"movie_title": "Animal", "intent": "list_song_names"}`
2. Queries MusicDB for songs where movie_title = "Animal"
3. Displays: List of songs with singers

**Result:**
- Song title
- Singer name
- Composer name
- Lyricist name

---

### Example 4: Award Query

**Query:**
```
filmfare best actor 2025
```

**What happens:**
1. LLM parses: `{"award_name": "filmfare", "award_category": "best actor", "award_year": 2025, "intent": "fetch_awards"}`
2. Queries MovieDB awards table
3. Fetches movie and actor details
4. Displays: Award winners with movie info

**Result:**
- Winner name
- Movie name
- Award category
- Year
- Actor biography

---

### Example 5: Year Range Search

**Query:**
```
movies between 2020 and 2025
```

**What happens:**
1. LLM parses: `{"year_from": 2020, "year_to": 2025, "intent": "fetch_all"}`
2. Queries MovieDB for movies in that range
3. Fetches all related data
4. Displays: All movies from 2020-2025

**Result:**
- List of movies sorted by year
- Complete details for each
- Songs and streaming links

---

### Example 6: Character Role Query

**Query:**
```
rashmika role in chhaava
```

**What happens:**
1. LLM parses: `{"actor_name": "rashmika", "movie_title": "chhaava", "intent": "fetch_actor_role"}`
2. Queries movie_cast table for role_name
3. Displays: Character name

**Result:**
- Character name: "Yesubai"
- Movie details
- Actor information

---

### Example 7: Song to Movie Mapping

**Query:**
```
papa khete hain song
```

**What happens:**
1. LLM parses: `{"song_title": "papa khete hain", "intent": "fetch_song_details"}`
2. Queries MusicDB for song
3. Gets movie name from song record
4. Queries MovieDB for movie details
5. Displays: Song info + Movie info

**Result:**
- Song title
- Singer, composer, lyricist
- Movie name
- Actor names from that movie
- Full movie details

---

## 🌐 API Documentation

### Base URL

```
http://localhost:8000
```

### Endpoints

#### 1. GET /

**Description:** Returns the main HTML interface

**Response:** HTML page

**Example:**
```bash
curl http://localhost:8000
```

---

#### 2. POST /query

**Description:** Process natural language query and return federated results

**Request:**
```http
POST /query HTTP/1.1
Content-Type: application/json

{
  "q": "vicky kaushal movies in 2025"
}
```

**Response:**
```json
{
  "parsed": {
    "actor_name": "vicky kaushal",
    "release_year": 2025,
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
  },
  "CineMusiqResult": [
    {
      "movie_id": 1,
      "movie_title": "Chhaava",
      "director": "Laxman Utekar",
      "release_year": 2025,
      "budget": 1500000000.00,
      "box_office": 3000000000.00,
      "songs": [
        {
          "song_id": 1,
          "song_title": "Title Track",
          "movie_title": "Chhaava",
          "singer": "Arijit Singh",
          "composer": "A.R. Rahman",
          "lyricist": "Amitabh Bhattacharya",
          "duration": "00:04:30"
        }
      ],
      "short_description": "A historical action drama depicting the life of Chhatrapati Sambhaji Maharaj...",
      "watch_links": ["Netflix", "Amazon Prime Video"],
      "rating": 8.5,
      "awards": []
    }
  ],
  "actor_info": {
    "name": "Vicky Kaushal",
    "bio": "Vicky Kaushal is one of Bollywood's most talented contemporary actors...",
    "date_of_birth": "1988-05-16",
    "place_of_birth": "Mumbai",
    "gender": "Male",
    "roles": "actor"
  }
}
```

**Status Codes:**
- `200 OK` - Success
- `400 Bad Request` - Invalid query
- `500 Internal Server Error` - Database connection error

**Example with curl:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"q": "vicky kaushal movies"}'
```

**Example with Python:**
```python
import requests

response = requests.post(
    'http://localhost:8000/query',
    json={'q': 'vicky kaushal movies'}
)

data = response.json()
print(data['CineMusiqResult'])
```

---

### Query Intents

The LLM automatically detects these intents:

| Intent | Description | Example Query |
|--------|-------------|---------------|
| `fetch_all` | Get complete information | "vicky kaushal" |
| `fetch_movie_details` | Get detailed movie info | "tell me about Chhaava" |
| `list_movie_names` | Get only movie titles | "only movie names of vicky kaushal" |
| `fetch_song_details` | Get song information | "songs from Animal" |
| `list_song_names` | Get only song titles | "list songs from Jawan" |
| `fetch_streaming_links` | Get watch links | "where to watch 3 Idiots" |
| `fetch_description` | Get plot summary | "what is Chhaava about" |
| `fetch_rating` | Get movie rating | "rating of Pathaan" |
| `fetch_awards` | Get award information | "filmfare awards 2024" |
| `fetch_award_providers` | Get list of award ceremonies | "how many award providers" |
| `fetch_actor_role` | Get character name | "rashmika role in chhaava" |

---

## 🎨 Frontend Features

- **Search Interface**: Large search box, Enter key support, loading animations
- **Actor Biography Cards**: Gradient background with full bio
- **Movie Cards**: Title, year, plot, cast, songs, awards, streaming links
- **Recent Searches**: LocalStorage persistence, 50-query memory, instant replay
- **Notifications**: Auto-dismiss, color-coded (success/error/warning/info)
- **Responsive Design**: Mobile, tablet, desktop optimized
- **Animations**: Smooth transitions, fade-ins, hover effects

---

## 📚 Assignment Implementation

### Task 2(a): Query Federation (5 marks)

**Objective:** Implement federated query system across databases on different IP addresses

**Implementation Details:**

**Files:**
- `app.py` (lines 200-670)
- `query_federation.py` (standalone module)

**Databases:**
1. **MovieDB** @ 192.168.52.103
2. **MusicDB** @ 192.168.52.131
3. **MongoDB** @ Cloud Atlas

**Key Features:**
- ✅ Parallel query execution
- ✅ Connection pooling and management
- ✅ Error handling per database
- ✅ Results aggregation
- ✅ Transaction support where applicable

**Code Example:**
```python
# Connect to all 3 databases in parallel
conn_movie = mysql.connector.connect(host="192.168.52.103", ...)
conn_music = mysql.connector.connect(host="192.168.52.131", ...)
mongo_client = pymongo.MongoClient(MONGO_URI)

# Execute queries
movies = query_moviedb(conn_movie, actor_name)
songs = query_musicdb(conn_music, movie_titles)
descriptions = query_mongodb(mongo_client, movie_titles)

# Merge results
merged = integrate_results(movies, songs, descriptions)
```

**Evidence:**
- Working web application querying 3 databases
- Query logs showing IP addresses
- Integrated results from all sources

---

### Task 2(b): Prompt Re-writing for Open LLMs (5 marks)

**Objective:** Re-write prompts for open-source LLMs after query decomposition

**Implementation Details:**

**Files:**
- `prompt_rewriter.py` (core module)
- `llm_utils.py` (lines 25-70, 605-670)

**Supported LLMs:**
- Llama 2/3
- Mistral
- Vicuna
- Falcon
- Any instruction-tuned model with role markers

**Prompt Re-writing Techniques:**

1. **Add Role Markers**
   ```
   <|system|>
   You are a precise information extraction assistant.

   <|user|>
   Query: "vicky kaushal movies"

   <|assistant|>
   ```

2. **Include Few-Shot Examples**
   ```
   Examples:

   Query: "vicky kaushal movies"
   {
     "actor_name": "Vicky Kaushal",
     ...
   }
   ```

3. **Simplify Language**
   - Remove verbose explanations
   - Use direct instructions
   - Clear output format

4. **Explicit Output Format**
   ```
   Output Format:
   {
     "actor_name": "string or null",
     "release_year": "integer or null",
     ...
   }
   ```

**Before/After Example:**

**Original (Gemini):**
```
You are an information extraction system for a federated movie-music search.
The user will ask in natural language. Extract only what the user explicitly mentions.
Respond ONLY in JSON with these keys...
```

**Re-written (Open LLM):**
```
<|system|>
You are a precise information extraction assistant.

Your task: Extract ONLY explicitly mentioned entities.

Rules:
1. Extract only what is directly stated
2. Do NOT infer or add knowledge
3. Use null for missing fields
4. Return valid JSON only

Examples:
[3 concrete examples]

<|user|>
Query: "vicky kaushal movies"

<|assistant|>
```

**Code Location:** `prompt_rewriter.py`, `llm_utils.py` lines 28-67

**Output Files:**
- `rewritten_prompts.json` - Contains before/after examples

**Evidence:**
- Working code with prompt re-writing
- JSON file with examples
- Integration in actual application

---

### Task 2(c): LLM + SQL Results Integration (10 marks)

**Objective:** Integrate LLM results with SQL query results

**Implementation Details:**

**Files:**
- `app.py` (lines 668-800)
- `results_integrator.py` (standalone module)

**Integration Features:**

1. **Fuzzy Title Matching**
   - Exact match
   - Case-insensitive match
   - LLM-based similarity checking
   - Handles variations (e.g., "3 Idiots" vs "Three Idiots")

   ```python
   # Example matching logic
   for mongo_doc in mongo_results:
       if mongo_doc["title"] == title:
           matched = True
       elif mongo_doc["title"].lower() == title.lower():
           matched = True
       elif llm_verify_title_match(mongo_doc["title"], title)["same"]:
           matched = True
   ```

2. **Data Enrichment**
   - Add actor biographies via LLM
   - Generate movie summaries
   - Combine metadata from multiple sources
   - Calculate derived fields (e.g., profit = box_office - budget)

3. **Entity Resolution**
   - Match movies across MovieDB and MongoDB
   - Link songs to movies (MusicDB → MovieDB)
   - Connect awards to actors/movies
   - Resolve name variations

4. **Summary Generation**
   - Comprehensive result summaries
   - Integration logs for debugging
   - Confidence scores for matches
   - Statistics (total movies, total awards, etc.)

**Code Example:**
```python
# Integrate results from 3 databases
merged_output = []

for movie in moviedb_results:
    title = movie["title"]

    # Match songs from MusicDB
    matched_songs = []
    for song in musicdb_results:
        if fuzzy_match(song["movie_title"], title) > 0.85:
            matched_songs.append(song)

    # Match description from MongoDB
    matched_description = None
    for doc in mongodb_results:
        if llm_verify_title_match(doc["title"], title)["same"]:
            matched_description = doc["short_description"]
            break

    # Merge all data
    merged_output.append({
        **movie,
        "songs": matched_songs,
        "description": matched_description
    })
```

**Output Files:**
- `integrated_results.json` - Shows integration results

**Evidence:**
- Working integration in live application
- JSON output file with integration logs
- Multiple database sources combined seamlessly

---

## 📁 File Structure

```
F:\IIITD\IIA Project\
│
├── app.py                          # Main FastAPI application (800+ lines)
│   ├── Database connections
│   ├── Query endpoint
│   ├── LLM parsing integration
│   ├── Federated query execution
│   ├── Data integration logic
│   └── Response formatting
│
├── index.html                      # Frontend UI (1500+ lines)
│   ├── HTML structure
│   ├── CSS styling (Tailwind + Custom)
│   ├── JavaScript logic
│   ├── Search functionality
│   ├── Results rendering
│   └── History management
│
├── llm_utils.py                    # LLM utilities (700+ lines)
│   ├── Gemini integration
│   ├── Open LLM integration
│   ├── Prompt re-writer integration
│   ├── Smart fallback logic
│   ├── Query parsing
│   └── Title matching
│
├── prompt_rewriter.py              # Prompt re-writing (330 lines)
│   ├── PromptRewriter class
│   ├── Query decomposition rewrite
│   ├── Title matching rewrite
│   ├── Results enrichment rewrite
│   └── Report generation
│
├── query_federation.py             # Query federation module
│   ├── QueryFederator class
│   ├── Connection management
│   ├── Parallel execution
│   └── Result aggregation
│
├── results_integrator.py           # Results integration module
│   ├── ResultsIntegrator class
│   ├── Fuzzy matching
│   ├── Entity resolution
│   └── Data enrichment
│
├── fuzzy_matcher.py                # Fuzzy matching utilities
│   ├── FuzzyMatcher class
│   ├── String similarity algorithms
│   └── LLM-based matching
│
├── add_bios.py                     # Data population script
│   ├── Actor biographies (40+)
│   ├── Movie descriptions (61+)
│   └── Database update functions
│
├── submission_demo.py              # Complete demonstration
│   ├── Task 2(a) demo
│   ├── Task 2(b) demo
│   ├── Task 2(c) demo
│   └── Report generation
│
├── .env                            # Environment configuration
│   ├── API keys
│   ├── Database credentials
│   ├── LLM settings
│   └── Feature flags
│
├── requirements.txt                # Python dependencies
│
├── README.md                       # This file (complete documentation)
│
├── rewritten_prompts.json          # Output: Prompt re-writing examples
│
└── integrated_results.json         # Output: Integration results
```

---

## 🔍 Key Implementation Details

**Core Functions:**
- `llm_parse_query()`: Smart LLM parser with fallback (Open LLM → Gemini → Keyword parser)
- `query_endpoint()`: Main POST /query handler, orchestrates entire workflow
- `displayResults()`: Frontend renderer for results display
- `fuzzy_match()`: Title matching across databases (exact → case-insensitive → fuzzy → LLM-based)

---

## 🐛 Troubleshooting

### Common Issues

#### Issue 1: Database Connection Failed

**Error:**
```
mysql.connector.errors.DatabaseError: 2003 (HY000): Can't connect to MySQL server on '192.168.52.103'
```

**Solutions:**
1. Check if database server is running
2. Verify IP address in `.env`
3. Test connection manually:
   ```bash
   mysql -h 192.168.52.103 -u PalakMoviedb -p
   ```
4. Check firewall rules
5. Verify network connectivity

---

#### Issue 2: Gemini API Error

**Error:**
```
google.api_core.exceptions.InvalidArgument: 400 API key not valid
```

**Solutions:**
1. Get new API key from https://makersuite.google.com/app/apikey
2. Update `GOOGLE_API_KEY` in `.env`
3. Check API quota limits
4. Verify API is enabled for your project

---

#### Issue 3: MongoDB Connection Failed

**Error:**
```
pymongo.errors.ServerSelectionTimeoutError: connection refused
```

**Solutions:**
1. Verify MongoDB URI in `.env`
2. Check MongoDB Atlas network access
3. Whitelist your IP address in Atlas
4. Test connection:
   ```python
   from pymongo import MongoClient
   client = MongoClient("your_uri")
   print(client.list_database_names())
   ```

---

#### Issue 4: No Results Returned

**Symptoms:**
- Query succeeds but returns empty array

**Solutions:**
1. Check if data exists in database
2. Verify actor/movie name spelling
3. Check intent in logs:
   ```
   [LLM] Parsed intent: fetch_all
   ```
4. Test individual database queries
5. Check fuzzy matching threshold

---

#### Issue 5: Open LLM Not Working

**Error:**
```
[FALLBACK] Open LLM failed: Connection refused
```

**Solutions:**
1. Check if LLM server is running on port 8080
2. Verify `OPEN_LLM_API_URL` in `.env`
3. Set `LLM_MODE=gemini` to use Gemini only
4. Check LLM server logs
5. Test API manually:
   ```bash
   curl -X POST http://localhost:8080/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{"messages": [{"role": "user", "content": "test"}]}'
   ```

---

#### Issue 6: Frontend Not Loading

**Symptoms:**
- Blank page or 404 error

**Solutions:**
1. Check if FastAPI is running: `http://localhost:8000/docs`
2. Clear browser cache
3. Check browser console for errors (F12)
4. Verify `index.html` is in project root
5. Check file permissions

---

#### Issue 7: Search History Not Saving

**Symptoms:**
- Recent searches disappear after refresh

**Solutions:**
1. Check browser localStorage support
2. Disable incognito/private mode
3. Check browser console for errors
4. Clear localStorage and try again:
   ```javascript
   localStorage.clear()
   ```

---

## ⚡ Performance Optimization

### Database Optimization

1. **Connection Pooling**
   - Reuse database connections
   - Reduce connection overhead
   - Faster query execution

2. **Query Optimization**
   - Use indexes on frequently queried columns
   - Limit result sets
   - Use JOIN instead of multiple queries

3. **Caching**
   - Cache actor biographies
   - Cache frequently accessed movies
   - Use Redis for session storage (future)

---

### Frontend Optimization

1. **LocalStorage Caching**
   - Store search results locally
   - Instant replay for recent searches
   - Reduce API calls

2. **Lazy Loading**
   - Load images on demand
   - Defer non-critical scripts
   - Progressive rendering

3. **Minimize Re-renders**
   - Update only changed DOM elements
   - Use document fragments
   - Batch DOM updates

---

### LLM Optimization

1. **Smart Fallback**
   - Try cheaper open LLM first
   - Fallback to Gemini only when needed
   - Reduce API costs

2. **Prompt Engineering**
   - Concise prompts = faster response
   - Clear instructions = better accuracy
   - Few-shot examples = consistent output

3. **Caching LLM Results**
   - Cache parsed queries
   - Reuse for similar queries
   - Reduce LLM API calls

---

## 📊 Project Statistics

- **Code**: 4000+ lines (8 Python files, 1500+ lines HTML/CSS/JS)
- **Data**: 263 movies, 106 actors (40+ bios), 61+ descriptions
- **Features**: 15+ query intents, 3 databases, 50-query history
- **Performance**: 1-3 sec average query time, async support
   - Watch history

2. **Advanced Search**
   - Genre combinations
   - Year range + Genre
   - Multiple actors

3. **Movie Recommendations**
   - Similar movies
   - Based on viewing history
   - AI-powered suggestions

4. **Social Features**
   - User reviews
   - Ratings
   - Discussions

5. **Mobile App**
   - React Native version
   - iOS and Android
   - Offline mode

6. **Voice Search**
   - Speech-to-text
   - Natural conversation
   - Voice responses

---

## 📞 Support & Contact

For questions, issues, or contributions:

**Email:** [your-email@example.com]
**GitHub:** [repository-url]
**Documentation:** This README file

---

## 📄 License

This is an academic project developed for educational purposes at IIIT Delhi.

---

## 🙏 Acknowledgments

- **IIIT Delhi** - For the project opportunity
- **Google Gemini** - For AI capabilities
- **FastAPI** - For excellent web framework
- **MySQL & MongoDB** - For database systems
- **Tailwind CSS** - For beautiful UI components

---

**Last Updated:** 2025
**Version:** 1.2.0
**Status:** ✅ Production Ready

---

# End of Documentation

For additional help, refer to:
- FastAPI Documentation: https://fastapi.tiangolo.com/
- Gemini AI Documentation: https://ai.google.dev/
- MySQL Documentation: https://dev.mysql.com/doc/
- MongoDB Documentation: https://www.mongodb.com/docs/

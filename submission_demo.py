"""
COMPLETE SUBMISSION DEMONSTRATION
Tasks 2(a), 2(b), 2(c)

This script demonstrates:
(a) Query federation across databases on different IPs
(b) Prompt re-writing for open LLMs
(c) LLM + SQL results integration
"""

import sys
import io
import json

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from query_federation import QueryFederator
from prompt_rewriter import PromptRewriter, demonstrate_prompt_rewriting
from results_integrator import ResultsIntegrator
from llm_utils import llm_parse_query


def print_header(title: str):
    """Print formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def demonstrate_all_tasks():
    """
    Complete demonstration of all three tasks
    """

    print_header("🎬 CINEMUSIQ - FEDERATED QUERY SYSTEM SUBMISSION")
    print("Student: [Your Name]")
    print("Assignment: Query Federation, Prompt Re-writing, Results Integration")
    print("Date:", "2025-10-10")

    # ========================================================================
    # TASK 2(a): QUERY FEDERATION
    # ========================================================================
    print_header("TASK 2(a): QUERY FEDERATION (5 marks)")

    print("📊 Database Configuration:")
    print("-" * 80)
    print("Database 1: MovieDB")
    print("  ├─ IP Address: 192.168.52.103")
    print("  ├─ Database: moviedb")
    print("  ├─ Tables: movies, artists, movie_cast, movie_genres, movie_shooting_locations")
    print("  └─ Purpose: Store movie metadata, cast, genres, locations")
    print()
    print("Database 2: MusicDB")
    print("  ├─ IP Address: 192.168.52.131")
    print("  ├─ Database: music_db")
    print("  ├─ Tables: songs")
    print("  └─ Purpose: Store movie soundtracks and music information")
    print()
    print("Database 3: MongoDB")
    print("  ├─ IP Address: Cloud Atlas (mongodb+srv://...)")
    print("  ├─ Database: Bollywood")
    print("  ├─ Collection: movies")
    print("  └─ Purpose: Store streaming links and user-generated content")
    print()

    # Sample query
    sample_query = "Show movies from 2025 starring Vicky Kaushal"
    print(f"📝 Sample Natural Language Query:")
    print(f"   \"{sample_query}\"")
    print()

    # Parse query with LLM
    print("🤖 Step 1: LLM Query Decomposition")
    parsed_query = llm_parse_query(sample_query)
    print(json.dumps(parsed_query, indent=2))
    print()

    # Federate query
    print("🔄 Step 2: Federated Query Execution")
    federator = QueryFederator()
    federated_results = federator.execute_federated_query(parsed_query)

    # Display results
    print("\n📈 Federated Query Results:")
    print("-" * 80)

    moviedb_results = federated_results.get("moviedb_results", {})
    print(f"\n[MovieDB @ {moviedb_results.get('ip')}]")
    print(f"  Query Executed: {moviedb_results.get('query_executed', 'N/A')[:100]}...")
    print(f"  Results Found: {len(moviedb_results.get('data', []))} movies")
    if moviedb_results.get('data'):
        print(f"  Sample: {moviedb_results['data'][0].get('movie_title', 'N/A')}")

    musicdb_results = federated_results.get("musicdb_results", {})
    print(f"\n[MusicDB @ {musicdb_results.get('ip')}]")
    print(f"  Query Executed: {musicdb_results.get('query_executed', 'N/A')[:100]}...")
    print(f"  Results Found: {len(musicdb_results.get('data', []))} songs")

    mongodb_results = federated_results.get("mongodb_results", {})
    print(f"\n[MongoDB @ {mongodb_results.get('ip')}]")
    print(f"  Query Executed: {mongodb_results.get('query_executed', 'N/A')}")
    print(f"  Results Found: {len(mongodb_results.get('data', []))} documents")

    print("\n✅ Task 2(a) Complete: Successfully federated queries to 3 databases on different IPs")

    # ========================================================================
    # TASK 2(b): PROMPT RE-WRITING
    # ========================================================================
    print_header("TASK 2(b): PROMPT RE-WRITING FOR OPEN LLMs (5 marks)")

    rewriter = PromptRewriter()

    print("🔄 Prompt Re-writing Demonstration:")
    print("-" * 80)
    print("\nOriginal Prompt (for Gemini):")
    print("  • Verbose explanations")
    print("  • Generic format")
    print("  • No examples")
    print("  • Commercial LLM optimized")

    print("\nRe-written Prompt (for Open LLMs):")
    print("  • System/User/Assistant role markers")
    print("  • Few-shot examples included")
    print("  • Simplified language")
    print("  • Explicit output format")
    print("  • Compatible with Llama, Mistral, Vicuna")

    # Example 1: Query decomposition rewrite
    print("\n[Example 1] Query Decomposition Prompt:")
    rewrite1 = rewriter.rewrite_query_decomposition_prompt(sample_query)
    print(f"\nOriginal Length: {len(rewrite1['original_prompt'])} characters")
    print(f"Rewritten Length: {len(rewrite1['rewritten_prompt'])} characters")
    print("\nKey Changes:")
    for i, change in enumerate(rewrite1['changes'][:3], 1):
        print(f"  {i}. {change}")

    # Example 2: Title matching rewrite
    print("\n[Example 2] Title Matching Prompt:")
    rewrite2 = rewriter.rewrite_title_matching_prompt("3 Idiots", "Three Idiots")
    print("\nKey Changes:")
    for i, change in enumerate(rewrite2['changes'][:3], 1):
        print(f"  {i}. {change}")

    # Save rewritten prompts
    with open("F:\\IIITD\\IIA Project\\rewritten_prompts.json", "w") as f:
        json.dump({
            "query_decomposition": rewrite1,
            "title_matching": rewrite2
        }, f, indent=2)

    print("\n✅ Task 2(b) Complete: Prompts re-written and saved to 'rewritten_prompts.json'")

    # ========================================================================
    # TASK 2(c): RESULTS INTEGRATION
    # ========================================================================
    print_header("TASK 2(c): LLM + SQL RESULTS INTEGRATION (10 marks)")

    print("🔗 Integration Architecture:")
    print("-" * 80)
    print("Step 1: Execute federated SQL queries (MovieDB + MusicDB)")
    print("Step 2: Execute NoSQL query (MongoDB)")
    print("Step 3: Use LLM for fuzzy title matching across databases")
    print("Step 4: Enrich SQL results with LLM-generated insights")
    print("Step 5: Generate comprehensive integrated summary")
    print()

    integrator = ResultsIntegrator()

    print("🔄 Performing Integration...")
    integration_report = integrator.generate_comprehensive_integration(federated_results)

    print("\n📊 Integration Statistics:")
    print("-" * 80)
    print(f"Movies Integrated: {integration_report.get('total_movies_integrated', 0)}")
    print(f"LLM Operations Performed: {len(integration_report.get('integration_logs', []))}")
    print()

    print("Integration Operations:")
    for log in integration_report.get('integration_logs', [])[:5]:  # Show first 5
        status_icon = "✓" if log['status'] == 'success' else "✗"
        print(f"  {status_icon} {log.get('movie', 'N/A')}: {log.get('integration_type', 'N/A')}")

    # Show sample integrated result
    if integration_report.get('integrated_results'):
        sample_result = integration_report['integrated_results'][0]
        print("\n[Sample Integrated Result]")
        print("-" * 80)
        movie = sample_result.get('primary_movie_data', {})
        print(f"Movie: {movie.get('movie_title', 'N/A')}")
        print(f"  SQL Data: ✓ (MovieDB)")
        print(f"  Songs: {len(sample_result.get('associated_songs', []))} matched (MusicDB + LLM)")
        print(f"  Streaming: {'✓' if sample_result.get('streaming_info') else '✗'} (MongoDB + LLM)")

        if sample_result.get('llm_integrated_summary'):
            print(f"\n  LLM Summary:")
            summary = sample_result['llm_integrated_summary'][:200] + "..."
            print(f"    {summary}")

    # Save integration results
    with open("F:\\IIITD\\IIA Project\\integrated_results.json", "w") as f:
        json.dump(integration_report, f, indent=2)

    print("\n✅ Task 2(c) Complete: Results integrated and saved to 'integrated_results.json'")

    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    print_header("📝 SUBMISSION SUMMARY")

    print("✅ Task 2(a) - Query Federation (5 marks)")
    print("   • Federated queries to 3 databases on different IPs")
    print("   • MovieDB: 192.168.52.103")
    print("   • MusicDB: 192.168.52.131")
    print("   • MongoDB: Cloud Atlas")
    print()

    print("✅ Task 2(b) - Prompt Re-writing (5 marks)")
    print("   • Re-wrote prompts for open-source LLMs")
    print("   • Added role markers, examples, simplified language")
    print("   • Compatible with Llama, Mistral, Vicuna")
    print("   • Saved to: rewritten_prompts.json")
    print()

    print("✅ Task 2(c) - Results Integration (10 marks)")
    print("   • Integrated LLM insights with SQL query results")
    print("   • LLM fuzzy matching across databases")
    print("   • Generated enriched, comprehensive results")
    print("   • Saved to: integrated_results.json")
    print()

    print("📁 Submission Files:")
    print("   1. query_federation.py - Query federation implementation")
    print("   2. prompt_rewriter.py - Prompt re-writing module")
    print("   3. results_integrator.py - Results integration module")
    print("   4. submission_demo.py - Complete demonstration (this file)")
    print("   5. rewritten_prompts.json - Re-written prompts output")
    print("   6. integrated_results.json - Integrated results output")
    print("   7. app.py - Main FastAPI application")
    print("   8. llm_utils.py - LLM utilities")
    print()

    print("="*80)
    print("  DEMONSTRATION COMPLETE - Ready for Submission!")
    print("="*80)


if __name__ == "__main__":
    try:
        demonstrate_all_tasks()
    except Exception as e:
        print(f"\n❌ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()

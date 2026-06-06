"""
Task 2(b): Prompt Re-writing Module
Re-writes LLM prompts for open-source LLMs after query decomposition
"""

from typing import Dict, List, Any
import json


class PromptRewriter:
    """
    Rewrites prompts from natural language queries to optimized prompts
    suitable for open-source LLMs (like Llama, Mistral, etc.)
    """

    def __init__(self):
        self.rewrite_history = []

    def rewrite_query_decomposition_prompt(self, user_query: str) -> Dict[str, str]:
        """
        Task 2(b): Re-writes the query decomposition prompt
        Converts generic prompt to format suitable for open LLMs
        """

        # Original prompt (for commercial LLMs like Gemini)
        original_prompt = f"""
        You are an information extraction system for a federated movie-music search.
        The user will ask in natural language, e.g.:
          - "Show movies from 2025 starring Vicky Kaushal"
          - "Tell me everything about Chhaava"
          - "List songs from Animal"
          - "Where can I watch 3 Idiots online?"

        Extract only what the user explicitly mentions.

        Respond ONLY in JSON with these keys:
        {{
            "actor_name": (string or null),
            "release_year": (integer or null),
            "movie_title": (string or null),
            "genre": (string or null),
            "intent": (string like "fetch movie details", "fetch song details", "fetch streaming links", or "fetch all")
        }}

        ❌ Do NOT fill in known facts (e.g., do not add 'Vicky Kaushal' unless the user mentions him).
        ❌ Do NOT guess or infer missing fields.
        ✅ Only extract what is written in the user's sentence.

        User Query: "{user_query}"
        """

        # Re-written prompt for open-source LLMs
        # More explicit, structured, with examples and clear formatting
        rewritten_prompt = f"""<|system|>
You are a precise information extraction assistant for a federated movie-music database system.

Your task: Extract ONLY explicitly mentioned entities from the user's query.

Rules:
1. Extract only what is directly stated
2. Do NOT infer or add knowledge
3. Use null for missing fields
4. Return valid JSON only

Output Format:
{{
    "actor_name": "string or null",
    "release_year": "integer or null",
    "movie_title": "string or null",
    "genre": "string or null",
    "intent": "fetch movie details|fetch song details|fetch streaming links|fetch all"
}}

Examples:

Query: "Show movies from 2025 starring Vicky Kaushal"
{{
    "actor_name": "Vicky Kaushal",
    "release_year": 2025,
    "movie_title": null,
    "genre": null,
    "intent": "fetch movie details"
}}

Query: "List songs from Animal"
{{
    "actor_name": null,
    "release_year": null,
    "movie_title": "Animal",
    "genre": null,
    "intent": "fetch song details"
}}

Query: "Where can I watch 3 Idiots online?"
{{
    "actor_name": null,
    "release_year": null,
    "movie_title": "3 Idiots",
    "genre": null,
    "intent": "fetch streaming links"
}}

<|user|>
Query: "{user_query}"

<|assistant|>
"""

        rewrite_record = {
            "user_query": user_query,
            "original_prompt": original_prompt,
            "rewritten_prompt": rewritten_prompt,
            "changes": [
                "Added explicit system/user/assistant tags for open LLMs",
                "Included concrete examples for few-shot learning",
                "Simplified language for better comprehension",
                "Added structured format markers",
                "Reduced verbose explanations",
                "Made output format more explicit"
            ]
        }

        self.rewrite_history.append(rewrite_record)

        return rewrite_record

    def rewrite_title_matching_prompt(self, title1: str, title2: str) -> Dict[str, str]:
        """
        Task 2(b): Re-writes title matching prompt for open LLMs
        """

        # Original prompt
        original_prompt = f"""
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

        # Re-written for open LLMs
        rewritten_prompt = f"""<|system|>
You are a movie title matching system. Compare two movie titles and determine if they refer to the same movie.

Accept variations like:
- Numerical vs word form (3 vs Three)
- Punctuation differences
- Subtitle additions
- Year tags

Output Format:
{{
    "same": true or false,
    "confidence": 0.0 to 1.0
}}

<|user|>
Title 1: "{title1}"
Title 2: "{title2}"

Do these titles refer to the same movie?

<|assistant|>
"""

        rewrite_record = {
            "title1": title1,
            "title2": title2,
            "original_prompt": original_prompt,
            "rewritten_prompt": rewritten_prompt,
            "changes": [
                "Added system/user/assistant role markers",
                "Made comparison criteria more explicit",
                "Simplified instructions",
                "Added clear output format",
                "Removed ambiguous phrases"
            ]
        }

        return rewrite_record

    def rewrite_results_enrichment_prompt(
        self,
        movie_data: Dict[str, Any],
        songs_data: List[Dict[str, Any]],
        streaming_data: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Task 2(b) + 2(c): Re-writes prompt for LLM-based results enrichment
        This prompt helps integrate and summarize federated query results
        """

        # Original prompt (generic)
        original_prompt = f"""
        Summarize the following movie information:
        Movie: {json.dumps(movie_data)}
        Songs: {json.dumps(songs_data)}
        Streaming: {json.dumps(streaming_data)}

        Provide a natural language summary.
        """

        # Re-written for open LLMs with structured integration
        rewritten_prompt = f"""<|system|>
You are a movie information synthesizer. Your task is to integrate and enrich data from multiple databases into a coherent summary.

Input Sources:
1. MovieDB: Basic movie information
2. MusicDB: Songs and music details
3. MongoDB: Streaming links and metadata

Output Requirements:
- Synthesize information across all sources
- Highlight key details (actors, director, year)
- List notable songs if available
- Mention streaming availability
- Keep summary concise (2-3 paragraphs)

<|user|>
Movie Information:
{json.dumps(movie_data, indent=2)}

Songs Information:
{json.dumps(songs_data, indent=2)}

Streaming Information:
{json.dumps(streaming_data, indent=2)}

Generate an integrated summary:

<|assistant|>
"""

        rewrite_record = {
            "original_prompt": original_prompt,
            "rewritten_prompt": rewritten_prompt,
            "changes": [
                "Added role-based formatting",
                "Explicit multi-source integration instructions",
                "Clear output requirements",
                "Structured data presentation",
                "Concise format specification"
            ]
        }

        return rewrite_record

    def generate_rewrite_report(self) -> str:
        """
        Generates a report of all prompt rewrites for submission
        """
        report = f"""
{'='*80}
TASK 2(b): PROMPT RE-WRITING REPORT
{'='*80}

Total Prompts Re-written: {len(self.rewrite_history)}

Re-writing Methodology:
1. Add explicit role markers (<|system|>, <|user|>, <|assistant|>)
2. Include few-shot examples for better learning
3. Simplify language and reduce verbosity
4. Make output formats more explicit
5. Add structured format markers
6. Remove ambiguous instructions

Open LLM Compatibility:
- Llama 2/3 format
- Mistral format
- Vicuna format
- Any instruction-tuned model

{'='*80}
"""
        return report


def demonstrate_prompt_rewriting():
    """
    Demonstrates prompt re-writing for submission
    """
    rewriter = PromptRewriter()

    print("\n" + "="*80)
    print("TASK 2(b): PROMPT RE-WRITING DEMONSTRATION")
    print("="*80)

    # Example 1: Query decomposition
    print("\n[1] Query Decomposition Prompt Re-writing:")
    print("-" * 80)
    user_query = "Show movies from 2025 starring Vicky Kaushal"
    result1 = rewriter.rewrite_query_decomposition_prompt(user_query)
    print(f"\nUser Query: {user_query}")
    print(f"\nChanges Applied:")
    for i, change in enumerate(result1["changes"], 1):
        print(f"  {i}. {change}")
    print(f"\nRewritten Prompt Length: {len(result1['rewritten_prompt'])} chars")
    print(f"Original Prompt Length: {len(result1['original_prompt'])} chars")

    # Example 2: Title matching
    print("\n[2] Title Matching Prompt Re-writing:")
    print("-" * 80)
    result2 = rewriter.rewrite_title_matching_prompt("3 Idiots", "Three Idiots")
    print(f"\nComparing: '3 Idiots' vs 'Three Idiots'")
    print(f"\nChanges Applied:")
    for i, change in enumerate(result2["changes"], 1):
        print(f"  {i}. {change}")

    # Example 3: Results enrichment
    print("\n[3] Results Enrichment Prompt Re-writing:")
    print("-" * 80)
    movie_data = {"title": "3 Idiots", "year": 2009, "director": "Rajkumar Hirani"}
    songs_data = [{"song": "All Is Well", "singer": "Shaan"}]
    streaming_data = {"netflix": "available"}
    result3 = rewriter.rewrite_results_enrichment_prompt(movie_data, songs_data, streaming_data)
    print(f"\nIntegrating data from 3 sources")
    print(f"\nChanges Applied:")
    for i, change in enumerate(result3["changes"], 1):
        print(f"  {i}. {change}")

    # Generate report
    print("\n" + rewriter.generate_rewrite_report())


if __name__ == "__main__":
    demonstrate_prompt_rewriting()

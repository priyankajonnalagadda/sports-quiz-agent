
from openai import OpenAI, APIError, AuthenticationError, NotFoundError, RateLimitError

from src.config import (
    OPENAI_API_KEY,
    DEFAULT_MODEL,
    OPENROUTER_BASE_URL,
)
from src.database import search_historical_facts
from src.search import get_live_news_context


# OpenRouter client
client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=OPENROUTER_BASE_URL,
)


def generate_quiz(sport, difficulty):
    """
    Generate a sports quiz using historical facts
    from ChromaDB and latest sports news.
    """

    try:
        # Retrieve historical facts
        historical = search_historical_facts(
            sport=sport,
            query=f"{sport} history records championships",
            n_results=3,
        )

        history_text = "\n".join(historical)

        # Retrieve latest sports news
        latest_news = get_live_news_context(sport)

        context = f"""
HISTORICAL FACTS
----------------
{history_text}

LATEST SPORTS NEWS
------------------
{latest_news}
"""

        system_prompt = f"""
You are an expert Sports Quiz Generator.

Generate accurate multiple-choice sports questions.

Use ONLY the supplied context.
Never invent facts.

Context:
{context}
"""

        user_prompt = f"""
Generate exactly 4 multiple-choice questions.

Sport: {sport}
Difficulty: {difficulty}

For each question use:

Question:
A)
B)
C)
D)

Correct Answer:

Explanation:

The explanation must be based only on the supplied context.
"""

        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            temperature=0.5,
            max_tokens=1200,
        )

        content = response.choices[0].message.content

        if not content:
            return "The AI returned an empty response. Please try again."

        return content

    except AuthenticationError:
        return (
            "OpenRouter authentication failed. "
            "Please check your API key in Streamlit Secrets."
        )

    except NotFoundError:
        return (
            f"Model '{DEFAULT_MODEL}' was not found or is unavailable. "
            "Please select a currently available OpenRouter model."
        )

    except RateLimitError:
        return (
            "OpenRouter rate limit or quota reached. "
            "Please check your account credits and try again."
        )

    except APIError as error:
        return f"OpenRouter API error: {error}"

    except Exception as error:
        return f"Quiz generation failed: {error}"

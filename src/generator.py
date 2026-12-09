
from openai import (
    OpenAI,
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
)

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
    Generate four sports quiz questions using:
    1. Historical facts from ChromaDB
    2. Latest sports news from DDGS
    3. OpenRouter LLM
    """

    try:
        # Step 1: Retrieve historical facts
        historical = search_historical_facts(
            sport=sport,
            query=f"{sport} history records championships",
            n_results=3,
        )

        if isinstance(historical, list):
            history_text = "\n".join(str(item) for item in historical)
        else:
            history_text = str(historical)

        if not history_text.strip():
            history_text = f"No historical facts found for {sport}."

        # Step 2: Retrieve latest sports news
        latest_news = get_live_news_context(sport)

        if not latest_news:
            latest_news = f"No recent {sport} news was found."

        # Step 3: Combine retrieved context
        context = f"""
HISTORICAL SPORTS FACTS
----------------------
{history_text}

LATEST SPORTS NEWS
------------------
{latest_news}
"""

        # Step 4: System prompt
        system_prompt = """
You are an expert sports quiz generator.

Create accurate and interesting multiple-choice sports questions.

Use the supplied context as your factual source.
Do not invent statistics, dates, winners, or records.

Return questions in a clear and readable format.
"""

        # Step 5: User prompt
        user_prompt = f"""
Generate exactly 4 multiple-choice quiz questions.

Sport: {sport}
Difficulty: {difficulty}

Use both historical facts and recent news where relevant.

Follow this exact format:

Question 1: [Question]

A) Option one
B) Option two
C) Option three
D) Option four

Correct Answer: [Option and answer]

Explanation: [Short explanation]

Repeat this format for all 4 questions.

Context:
{context}
"""

        # Step 6: Call OpenRouter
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
            max_tokens=1500,
        )

        # Step 7: Extract response
        if not response.choices:
            raise ValueError("The AI model returned no choices.")

        choice = response.choices[0]
        message = choice.message
        content = message.content

        # Step 8: Handle empty response
        if not content or not content.strip():
            finish_reason = choice.finish_reason

            raise ValueError(
                "The AI model returned an empty response. "
                f"Finish reason: {finish_reason}. "
                "Try another available OpenRouter model."
            )

        return content.strip()

    except AuthenticationError:
        return (
            "Authentication failed. Please check your "
            "OpenRouter API key in Streamlit Secrets."
        )

    except NotFoundError:
        return (
            f"Model '{DEFAULT_MODEL}' is unavailable. "
            "Please check the model ID in src/config.py."
        )

    except RateLimitError:
        return (
            "OpenRouter rate limit or credits exceeded. "
            "Check your OpenRouter account."
        )

    except APIError as error:
        return f"OpenRouter API error: {error}"

    except Exception as error:
        return f"Quiz generation failed: {error}"

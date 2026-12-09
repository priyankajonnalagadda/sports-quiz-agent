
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
    timeout=90.0,
    max_retries=2,
)


def generate_quiz(sport, difficulty):
    """
    Generate four concise sports quiz questions using
    historical ChromaDB facts and live sports news.
    """

    try:
        # 1. Retrieve historical sports facts
        historical = search_historical_facts(
            sport=sport,
            query=f"{sport} history records championships",
            n_results=3,
        )

        if isinstance(historical, list):
            history_text = "\n".join(str(item) for item in historical)
        else:
            history_text = str(historical or "")

        if not history_text.strip():
            history_text = "No historical facts were retrieved."

        # 2. Retrieve latest sports news
        try:
            latest_news = get_live_news_context(sport)
        except Exception as error:
            print(f"News retrieval warning: {error}")
            latest_news = "Latest news is currently unavailable."

        if not latest_news:
            latest_news = "Latest news is currently unavailable."

        # Keep context compact to avoid using too many tokens
        context = f"""
HISTORICAL FACTS:
{history_text[:3500]}

LATEST SPORTS NEWS:
{str(latest_news)[:2500]}
"""

        # 3. Prompts
        system_prompt = """
You are a reliable sports quiz generator.

Generate accurate multiple-choice questions.
Use the supplied context for factual information.
Do not invent facts or statistics.
Keep questions and explanations concise.
"""

        user_prompt = f"""
Create exactly 4 multiple-choice questions.

Sport: {sport}
Difficulty: {difficulty}

Use this format:

Question 1: Question text
A) Option
B) Option
C) Option
D) Option
Correct Answer: A) Answer
Explanation: One short sentence.

Repeat for Questions 2, 3 and 4.

Use the supplied context:
{context}
"""

        # 4. Generate quiz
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
            temperature=0.3,
            max_tokens=4000,
        )

        # 5. Validate response
        if not response.choices:
            return "The AI model did not return any quiz questions."

        choice = response.choices[0]
        content = choice.message.content

        if not content or not content.strip():
            return (
                "The AI returned an empty response. "
                f"Finish reason: {choice.finish_reason}. "
                "Please try again."
            )

        if choice.finish_reason == "length":
            return (
                "The AI response was cut off because the model "
                "reached its output limit. Please try again or "
                "use a model with a higher output-token limit."
            )

        return content.strip()

    except AuthenticationError:
        return (
            "OpenRouter authentication failed. "
            "Check your API key in Streamlit Secrets."
        )

    except NotFoundError:
        return (
            f"Model '{DEFAULT_MODEL}' was not found. "
            "Check the model ID in src/config.py."
        )

    except RateLimitError:
        return (
            "OpenRouter rate limit or credit limit reached. "
            "Check your OpenRouter account."
        )

    except APIError as error:
        return f"OpenRouter API error: {error}"

    except Exception as error:
        return f"Quiz generation failed: {error}"

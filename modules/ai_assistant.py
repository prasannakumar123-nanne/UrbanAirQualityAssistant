
import os
import time

from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.8-flash"


def generate_with_retry(prompt):
    """Generate Gemini response with automatic retry."""

    if not API_KEY:
        return None, "Gemini API key is missing. Check your .env file."

    client = genai.Client(api_key=API_KEY)

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            return response.text, None

        except Exception as error:
            error_message = str(error)

            if ("503" in error_message or "UNAVAILABLE" in error_message):
                if attempt < 2:
                    time.sleep(3)
                    continue

                return None, (
                    "Gemini is currently experiencing high demand. "
                    "Please try again after a few minutes."
                )

            return None, f"Gemini API error: {error_message}"

    return None, "Unable to generate an AI response."


def explain_air_quality(city, aqi, category, pollutants):
    """Generate an AI explanation of the air quality."""

    prompt = f"""
You are an Urban Air Quality Assistant.

Analyze the following air quality information.

City: {city}
US AQI: {aqi}
AQI Category: {category}
Pollutant readings: {pollutants}

Provide your answer using these sections:

1. Air Quality Summary
2. What these pollution levels mean
3. Practical recommendations for today
4. Outdoor activity guidance
5. Advice for sensitive groups

Use simple English and short bullet points.
Do not invent missing measurements.
Do not diagnose diseases or replace professional medical advice.
Clearly mention that recommendations are general guidance.
"""

    answer, error = generate_with_retry(prompt)

    if error:
        return error

    return answer or "AI could not generate an explanation."


def ask_air_quality_question(question, city, aqi, category):
    """Answer questions using the available air-quality context."""

    prompt = f"""
You are a helpful Urban Air Quality Assistant.

Current city: {city}
Current US AQI: {aqi}
AQI category: {category}

User question: {question}

Answer clearly and simply.
Use the provided information without inventing live measurements.
Give general safety guidance, not medical diagnoses.
"""

    answer, error = generate_with_retry(prompt)

    if error:
        return error

    return answer or "No answer was generated."

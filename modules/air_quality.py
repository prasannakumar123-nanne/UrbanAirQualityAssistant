
import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def search_city(city):
    """Find an Indian city and return its coordinates."""

    if not city or not city.strip():
        return None

    city = city.strip()

    aliases = {
        "bangalore": "Bengaluru",
        "bombay": "Mumbai",
        "calcutta": "Kolkata",
        "madras": "Chennai"
    }

    search_name = aliases.get(city.lower(), city)

    # Try multiple search formats for better results.
    search_queries = [
        search_name,
        search_name + ", India"
    ]

    for query in search_queries:

        try:
            response = requests.get(
                GEOCODING_URL,
                params={
                    "name": query,
                    "count": 100,
                    "language": "en",
                    "format": "json",
                    "countryCode": "IN"
                },
                timeout=20
            )

            response.raise_for_status()

            results = response.json().get("results", [])

            # Keep Indian locations only.
            indian_results = [
                item for item in results
                if item.get("country_code", "").upper() == "IN"
            ]

            if indian_results:

                # Prefer the most populated matching location.
                place = max(
                    indian_results,
                    key=lambda item: item.get("population", 0) or 0
                )

                return {
                    "name": place.get("name", search_name),
                    "country": place.get("country", "India"),
                    "admin1": place.get("admin1", ""),
                    "latitude": place["latitude"],
                    "longitude": place["longitude"]
                }

        except requests.RequestException as error:
            print("Geocoding connection error:", error)

        except (KeyError, TypeError, ValueError) as error:
            print("Geocoding data error:", error)

    return None


def get_air_quality(latitude, longitude):
    """Retrieve current and hourly air-quality data."""

    try:
        response = requests.get(
            AIR_QUALITY_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "us_aqi,pm2_5,pm10,"
                    "carbon_monoxide,nitrogen_dioxide,"
                    "sulphur_dioxide,ozone"
                ),
                "hourly": "us_aqi,pm2_5,pm10",
                "forecast_days": 2,
                "timezone": "auto"
            },
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print("Air quality API error:", error)
        return {"error": str(error)}


def get_aqi_category(aqi):

    if aqi is None:
        return "Unavailable"

    if aqi <= 50:
        return "Good"

    elif aqi <= 100:
        return "Moderate"

    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"

    elif aqi <= 200:
        return "Unhealthy"

    elif aqi <= 300:
        return "Very Unhealthy"

    else:
        return "Hazardous"

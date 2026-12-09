
import requests

def get_weather(location):

    # Convert city name into coordinates
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo = requests.get(
        geo_url,
        params={"name": location, "count": 1, "language": "en"},
        timeout=15
    ).json()

    if not geo.get("results"):
        return f"Location '{location}' not found."

    place = geo["results"][0]

    lat = place["latitude"]
    lon = place["longitude"]

    # Get current weather
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,precipitation"
    }

    data = requests.get(
        url, params=params, timeout=15
    ).json()

    weather = data["current"]

    return (
        f"Weather in {place['name']}: "
        f"{weather['temperature_2m']}°C, "
        f"feels like {weather['apparent_temperature']}°C, "
        f"humidity {weather['relative_humidity_2m']}%, "
        f"wind {weather['wind_speed_10m']} km/h."
    )


if __name__ == "__main__":
    while True:
        city = input("Enter your city: ")
        print(get_weather(city))

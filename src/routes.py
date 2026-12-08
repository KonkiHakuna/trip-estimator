import os
import requests


def get_coordinates(location):
    api_key = os.getenv("ORS_API_KEY")

    if not api_key:
        print("API key is missing.")
        return None

    headers = {
        "Authorization": api_key
    }

    params = {
        "text": location,
        "size": 1
    }

    try:
        response = requests.get(
            "https://api.heigit.org/pelias/v1/search",
            headers=headers,
            params=params,
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        if not data["features"]:
            return None

        # Extract the relevant information from the best location match.
        feature = data["features"][0]
        properties = feature["properties"]

        return {
            "name": properties["name"],
            "country": properties.get("country"),
            "country_code": properties.get("country_a"),
            "coordinates": feature["geometry"]["coordinates"]
        }

    except requests.exceptions.RequestException as e:
        print(e)
        return None

def get_route(start, end):
    api_key = os.getenv("ORS_API_KEY")

    if not api_key:
        print("API key is missing.")
        return None

    headers = {
        "Authorization": api_key
    }

    params = {
        "start": f"{start[0]},{start[1]}",
        "end": f"{end[0]},{end[1]}"
    }

    try:
        response = requests.get(
            "https://api.heigit.org/openrouteservice/v2/directions/driving-car",
            headers=headers,
            params=params,
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        if not data["features"]:
            return None

        route = data["features"][0]
        summary = route["properties"]["summary"]

        return{
            "distance_km": summary["distance"] / 1000,
            "duration_hours": summary["duration"] / 3600
        }

    except requests.exceptions.RequestException as e:
        print(e)
        return None

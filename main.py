from src.routes import get_coordinates, get_route


def main():
    departure = get_coordinates("Warsaw, Poland")
    destination = get_coordinates("Prague, Czechia")

    if departure is None or destination is None:
        return

    route = get_route(
        departure["coordinates"],
        destination["coordinates"]
    )

    if route is not None:
        print(f"Distance: {route['distance_km']:.2f} km")
        print(f"Duration: {route['duration_hours']:.2f} h")


if __name__ == "__main__":
    main()

import folium


def create_accident_map(latitude, longitude, location_name):

    accident_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=14
    )

    folium.Marker(
        location=[latitude, longitude],
        popup=f"Accident Location: {location_name}",
        tooltip="Reported Accident",
        icon=folium.Icon(
            color="red",
            icon="warning-sign"
        )
    ).add_to(accident_map)

    return accident_map


def validate_coordinates(latitude, longitude):

    try:
        latitude = float(latitude)
        longitude = float(longitude)

        if not (-90 <= latitude <= 90):
            return False

        if not (-180 <= longitude <= 180):
            return False

        return True

    except (ValueError, TypeError):
        return False

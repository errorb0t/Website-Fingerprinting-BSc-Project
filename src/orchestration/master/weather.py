import json
import os

import requests_cache
from retry_requests import retry


class Weather:

    def __init__(self):
        cached_session = requests_cache.CachedSession(".cache", expire_after=60)
        self.session = retry(cached_session, retries=5, backoff_factor=0.2)

    def get_openmeteo(self) -> dict:
        """API Docs: https://open-meteo.com/en/docs"""
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": float(os.environ["WEATHER_LATITUDE"]),
            "longitude": float(os.environ["WEATHER_LONGITUDE"]),
            "models": "icon_seamless",
            "current": [
                "temperature_2m",
                "relative_humidity_2m",
                "pressure_msl",
                "cloud_cover_low",
                "cloud_cover_mid",
                "cloud_cover_high",
                "wind_speed_10m",
                "wind_speed_80m",
                "shortwave_radiation",
                "direct_radiation",
                "diffuse_radiation",
                "precipitation",
                "snowfall",
                "rain",
                "showers",
                "visibility",
                "is_day",
            ],
            "timezone": "auto",
        }
        openmeteo = self.session.get(url, params).json()
        return openmeteo["current"]

    def get_metar(self):
        """API Docs: https://aviationweather.gov/help/data/#metar"""
        url = "https://aviationweather.gov/api/data/metar"
        params = {
            "ids": os.environ["WEATHER_AIRPORT_CODES"],
            "format": "json",
        }
        metar = self.session.get(url, params=params).json()
        return metar


if __name__ == "__main__":

    w = Weather()
    openmeteo = w.get_openmeteo()
    with open("data.json", "w") as file:
        file.write(json.dumps(openmeteo))

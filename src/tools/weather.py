from datetime import date

import requests
from pydantic import BaseModel, Field

from src.schemas import DailyWeather, WeatherForecast


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
MAX_FORECAST_DAYS = 16
REQUEST_TIMEOUT = 10


class GeocodingLocation(BaseModel):
    """Represent a location returned by the geocoding API.

    Attributes:
        name: Resolved location name.
        country: Country of the resolved location, if available.
        latitude: Geographical latitude.
        longitude: Geographical longitude.
    """

    name: str
    country: str | None = None
    latitude: float
    longitude: float


class GeocodingResponse(BaseModel):
    """Represent the response returned by the geocoding API.

    Attributes:
        results: List of matching geographical locations.
    """

    results: list[GeocodingLocation] = Field(default_factory=list)


class DailyWeatherData(BaseModel):
    """Represent raw daily weather data returned by Open-Meteo.

    Attributes:
        time: Dates covered by the weather forecast.
        temperature_2m_min: Minimum daily temperatures.
        temperature_2m_max: Maximum daily temperatures.
        precipitation_probability_max: Maximum daily precipitation
            probabilities.
    """

    time: list[date]
    temperature_2m_min: list[float]
    temperature_2m_max: list[float]
    precipitation_probability_max: list[int | None]


class ForecastResponse(BaseModel):
    """Represent the response returned by the weather forecast API.

    Attributes:
        daily: Daily weather forecast data.
    """

    daily: DailyWeatherData


class WeatherTool:
    """Retrieve weather forecasts using the Open-Meteo API."""

    @staticmethod
    def _get_location(destination: str) -> GeocodingLocation:
        """Resolve a destination into geographical coordinates.

        Args:
            destination: Name of the travel destination.

        Returns:
            GeocodingLocation: Resolved geographical location.

        Raises:
            ValueError: If no matching location is found.
            requests.RequestException: If the API request fails.
            ValidationError: If the API response is invalid.
        """
        response = requests.get(
            GEOCODING_URL,
            params={
                "name": destination,
                "count": 1,
                "language": "en",
            },
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        data = GeocodingResponse.model_validate_json(response.text)

        if not data.results:
            raise ValueError(f"Location not found: {destination}")

        return data.results[0]

    def get_forecast(
        self,
        destination: str,
        days: int = 3,
    ) -> WeatherForecast:
        """Retrieve a daily weather forecast for a destination.

        Args:
            destination: Name of the travel destination.
            days: Number of forecast days starting from today.

        Returns:
            WeatherForecast: Structured weather forecast data.

        Raises:
            ValueError: If the destination, forecast duration or daily
                data is invalid.
            requests.RequestException: If an API request fails.
            ValidationError: If the API response is invalid.
        """
        if not destination.strip():
            raise ValueError("Destination cannot be empty")

        if not 1 <= days <= MAX_FORECAST_DAYS:
            raise ValueError("Forecast days must be between 1 and 16")

        location = self._get_location(destination.strip())

        response = requests.get(
            FORECAST_URL,
            params={
                "latitude": location.latitude,
                "longitude": location.longitude,
                "daily": (
                    "temperature_2m_min,"
                    "temperature_2m_max,"
                    "precipitation_probability_max"
                ),
                "forecast_days": days,
                "temperature_unit": "celsius",
                "timezone": "auto",
            },
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        data = ForecastResponse.model_validate_json(response.text)
        daily = data.daily

        daily_forecasts = [
            DailyWeather(
                forecast_date=forecast_date,
                temperature_min=temp_min,
                temperature_max=temp_max,
                precipitation_probability=probability,
            )
            for forecast_date, temp_min, temp_max, probability in zip(
                daily.time,
                daily.temperature_2m_min,
                daily.temperature_2m_max,
                daily.precipitation_probability_max,
                strict=True,
            )
        ]

        return WeatherForecast(
            destination=location.name,
            country=location.country,
            latitude=location.latitude,
            longitude=location.longitude,
            daily_forecasts=daily_forecasts,
        )
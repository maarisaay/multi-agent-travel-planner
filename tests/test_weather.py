import json
from datetime import date
from unittest.mock import Mock, patch

import pytest

from src.tools.weather import WeatherTool


def test_get_forecast() -> None:
    """Verify that weather data is retrieved and transformed correctly."""
    geocoding_response = Mock()
    geocoding_response.text = json.dumps({
        "results": [
            {
                "name": "Rome",
                "country": "Italy",
                "latitude": 41.90,
                "longitude": 12.49,
            }
        ]
    })

    forecast_response = Mock()
    forecast_response.text = json.dumps({
        "daily": {
            "time": ["2026-12-15"],
            "temperature_2m_min": [8.0],
            "temperature_2m_max": [16.0],
            "precipitation_probability_max": [20],
        }
    })

    with patch(
        "src.tools.weather.requests.get",
        side_effect=[geocoding_response, forecast_response],
    ) as mock_get:
        result = WeatherTool().get_forecast("Rome", days=1)

    assert result.destination == "Rome"
    assert result.country == "Italy"
    assert len(result.daily_forecasts) == 1

    daily = result.daily_forecasts[0]

    assert daily.forecast_date == date(2026, 12, 15)
    assert daily.temperature_min == 8.0
    assert daily.temperature_max == 16.0
    assert daily.precipitation_probability == 20
    assert mock_get.call_count == 2


@pytest.mark.parametrize("days", [-1, 0, 17])
def test_invalid_forecast_days(days: int) -> None:
    """Verify that unsupported forecast durations are rejected.

    Args:
        days: Invalid number of forecast days.
    """
    with pytest.raises(ValueError, match="Forecast days"):
        WeatherTool().get_forecast("Rome", days=days)


def test_location_not_found() -> None:
    """Verify that an unknown destination raises an error."""
    response = Mock()
    response.text = json.dumps({"results": []})

    with patch(
        "src.tools.weather.requests.get",
        return_value=response,
    ):
        with pytest.raises(ValueError, match="Location not found"):
            WeatherTool().get_forecast("Unknown destination")


def test_empty_destination() -> None:
    """Verify that an empty destination is rejected."""
    with pytest.raises(ValueError, match="Destination cannot be empty"):
        WeatherTool().get_forecast(" ")
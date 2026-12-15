from unittest.mock import Mock

import pytest
from langchain_core.language_models import BaseChatModel

from src.agents.itinerary import ItineraryAgent
from src.schemas import (
    Attraction,
    DayPlan,
    DestinationResult,
    Itinerary,
    TravelRequest,
)


@pytest.fixture
def travel_request() -> TravelRequest:
    """Create a sample travel request for itinerary tests.

    Returns:
        TravelRequest: Sample travel requirements.
    """
    return TravelRequest(
        destination="Rome",
        duration_days=1,
        budget=1000,
    )


@pytest.fixture
def destination_result() -> DestinationResult:
    """Create sample attraction recommendations.

    Returns:
        DestinationResult: Sample destination recommendations.
    """
    return DestinationResult(
        destination="Rome",
        attractions=[
            Attraction(
                name="Colosseum",
                description="Ancient Roman amphitheatre.",
                category="History",
                indoor=False,
            )
        ],
    )


def test_itinerary_agent(
    travel_request: TravelRequest,
    destination_result: DestinationResult,
) -> None:
    """Verify that the itinerary agent returns a valid travel plan.

    Args:
        travel_request: Sample travel requirements.
        destination_result: Sample attraction recommendations.
    """
    expected = Itinerary(
        destination="Rome",
        days=[
            DayPlan(
                day=1,
                attractions=["Colosseum"],
                notes="Explore ancient Rome.",
            )
        ],
    )

    llm = Mock(spec=BaseChatModel)
    structured_model = llm.with_structured_output.return_value
    structured_model.invoke.return_value = expected

    agent = ItineraryAgent(llm)

    result = agent.run(travel_request, destination_result)

    assert result == expected


@pytest.mark.parametrize(
    ("day", "attraction", "error"),
    [
        (2, "Colosseum", "Invalid itinerary day sequence"),
        (1, "Unknown attraction", "Unknown attraction"),
    ],
)
def test_invalid_itinerary(
    travel_request: TravelRequest,
    destination_result: DestinationResult,
    day: int,
    attraction: str,
    error: str,
) -> None:
    """Verify that invalid travel itineraries are rejected.

    Args:
        travel_request: Sample travel requirements.
        destination_result: Sample attraction recommendations.
        day: Generated travel day number.
        attraction: Generated attraction name.
        error: Expected validation error message.
    """
    llm = Mock(spec=BaseChatModel)
    structured_model = llm.with_structured_output.return_value

    structured_model.invoke.return_value = Itinerary(
        destination="Rome",
        days=[
            DayPlan(
                day=day,
                attractions=[attraction],
                notes="Sample notes.",
            )
        ],
    )

    agent = ItineraryAgent(llm)

    with pytest.raises(ValueError, match=error):
        agent.run(travel_request, destination_result)
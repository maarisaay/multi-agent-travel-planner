from unittest.mock import Mock

from src.agents.destination import DestinationAgent
from src.agents.itinerary import ItineraryAgent
from src.schemas import (
    Attraction,
    DayPlan,
    DestinationResult,
    Itinerary,
    TravelRequest,
)
from src.workflows.graph import create_travel_graph


def test_travel_graph() -> None:
    """Verify that the workflow passes data between travel agents."""
    request = TravelRequest(
        destination="Rome",
        duration_days=1,
        budget=1000,
    )

    recommendations = DestinationResult(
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

    itinerary = Itinerary(
        destination="Rome",
        days=[
            DayPlan(
                day=1,
                attractions=["Colosseum"],
                notes="Explore ancient Rome.",
            )
        ],
    )

    destination_agent = Mock(spec=DestinationAgent)
    destination_agent.run.return_value = recommendations

    itinerary_agent = Mock(spec=ItineraryAgent)
    itinerary_agent.run.return_value = itinerary

    graph = create_travel_graph(
        destination_agent=destination_agent,
        itinerary_agent=itinerary_agent,
    )

    result = graph.invoke({"travel_request": request})

    assert result["travel_request"] == request
    assert result["destination_result"] == recommendations
    assert result["itinerary"] == itinerary

    destination_agent.run.assert_called_once_with(request)

    itinerary_agent.run.assert_called_once_with(
        request=request,
        destination_result=recommendations,
    )
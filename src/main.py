from src.agents.destination import DestinationAgent
from src.agents.itinerary import ItineraryAgent
from src.config import load_settings
from src.llm import create_llm
from src.schemas import TravelRequest
from src.workflows.graph import create_travel_graph


def main() -> None:
    """Run the travel planning workflow with a sample request."""
    settings = load_settings()
    llm = create_llm(settings)

    destination_agent = DestinationAgent(llm)
    itinerary_agent = ItineraryAgent(llm)

    graph = create_travel_graph(
        destination_agent=destination_agent,
        itinerary_agent=itinerary_agent,
    )

    request = TravelRequest(
        destination="Mexico City",
        duration_days=4,
        budget=2000,
        currency="PLN",
        travelers=1,
        interests=[
            "history",
            "local food",
            "architecture",
            "hidden gems",
        ],
    )

    result = graph.invoke({"travel_request": request})

    itinerary = result["itinerary"]

    print(itinerary.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
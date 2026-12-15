from src.agents.destination import DestinationAgent
from src.config import load_settings
from src.llm import create_llm
from src.schemas import TravelRequest


def main() -> None:
    """Run the travel planner with a sample travel request."""
    settings = load_settings()
    llm = create_llm(settings)

    agent = DestinationAgent(llm)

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

    result = agent.run(request)

    print(result.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
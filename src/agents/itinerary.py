from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from src.schemas import DestinationResult, Itinerary, TravelRequest


class ItineraryAgent:
    """Generate personalized day-by-day travel itineraries.

    Attributes:
        _model: Language model configured for structured output.
    """

    def __init__(self, llm: BaseChatModel) -> None:
        """Initialize the itinerary agent.

        Args:
            llm: Language model used to generate travel itineraries.
        """
        self._model = llm.with_structured_output(Itinerary)

    def run(
        self,
        request: TravelRequest,
        destination_result: DestinationResult,
    ) -> Itinerary:
        """Generate an itinerary from travel preferences and attractions.

        Args:
            request: User requirements and travel preferences.
            destination_result: Attractions recommended by the destination
                agent.

        Returns:
            Itinerary: Personalized day-by-day travel plan.

        Raises:
            TypeError: If the model returns an unexpected result type.
            ValueError: If the itinerary contains invalid days or attractions.
        """
        messages = [
            SystemMessage(
                content=(
                    "You are a professional travel itinerary planner. "
                    "Create a realistic day-by-day travel itinerary based "
                    "on the user's preferences and recommended attractions. "
                    "Use only attractions from the provided list. "
                    "Preserve their exact names. "
                    "Group nearby attractions together where possible. "
                    "Avoid overcrowding individual days. "
                    "Include exactly the requested number of days, "
                    "numbered consecutively starting from one. "
                    "Allow free time when appropriate. "
                    "Do not invent prices or opening hours."
                )
            ),
            HumanMessage(
                content=(
                    f"Travel request:\n{request.model_dump_json()}\n\n"
                    f"Recommended attractions:\n"
                    f"{destination_result.model_dump_json()}"
                )
            ),
        ]

        result = self._model.invoke(messages)

        if not isinstance(result, Itinerary):
            raise TypeError("Unexpected itinerary result type")

        self._validate_itinerary(result, request, destination_result)

        return result

    @staticmethod
    def _validate_itinerary(
        itinerary: Itinerary,
        request: TravelRequest,
        destination_result: DestinationResult,
    ) -> None:
        """Validate itinerary days and recommended attractions.

        Args:
            itinerary: Generated travel itinerary.
            request: Original travel requirements.
            destination_result: Available attraction recommendations.

        Raises:
            ValueError: If the itinerary contains invalid days or attractions.
        """
        expected_days = list(range(1, request.duration_days + 1))
        actual_days = [day.day for day in itinerary.days]

        if actual_days != expected_days:
            raise ValueError("Invalid itinerary day sequence")

        available_attractions = {
            attraction.name
            for attraction in destination_result.attractions
        }

        for day in itinerary.days:
            for attraction in day.attractions:
                if attraction not in available_attractions:
                    raise ValueError(
                        f"Unknown attraction: {attraction}"
                    )
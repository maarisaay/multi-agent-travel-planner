from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from src.schemas import DestinationResult, TravelRequest


class DestinationAgent:
    """Generate attraction recommendations for a planned trip.

    Attributes:
        _model: Language model configured for structured output.
    """

    def __init__(self, llm: BaseChatModel) -> None:
        """Initialize the destination agent.

        Args:
            llm: Language model used to generate recommendations.
        """
        self._model = llm.with_structured_output(DestinationResult)

    def run(self, request: TravelRequest) -> DestinationResult:
        """Generate attraction recommendations for a travel request.

        Args:
            request: User requirements and travel preferences.

        Returns:
            DestinationResult: Recommended attractions for the trip.

        Raises:
            TypeError: If the model returns an unexpected result type.
        """
        messages = [
            SystemMessage(
                content=(
                    "You are a travel destination specialist. "
                    "Recommend tourist attractions based on the user's "
                    "destination, interests, budget and trip duration. "
                    "Include both popular and less touristy attractions. "
                    "Do not invent attractions or unverified prices. "
                    "Provide up to 10 relevant recommendations."
                )
            ),
            HumanMessage(content=request.model_dump_json()),
        ]

        result = self._model.invoke(messages)

        if not isinstance(result, DestinationResult):
            raise TypeError("Unexpected destination result type")

        return result
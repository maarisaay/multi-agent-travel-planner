from __future__ import annotations

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from src.agents.destination import DestinationAgent
from src.agents.itinerary import ItineraryAgent
from src.schemas import DestinationResult, Itinerary
from src.workflows.state import TravelState


def create_travel_graph(
    destination_agent: DestinationAgent,
    itinerary_agent: ItineraryAgent,
) -> CompiledStateGraph[TravelState, None, TravelState, TravelState]:
    """Build and compile the travel planning workflow.

    Args:
        destination_agent: Agent responsible for attraction recommendations.
        itinerary_agent: Agent responsible for itinerary generation.

    Returns:
        CompiledStateGraph: Executable travel planning workflow.
    """

    def destination_node(
        state: TravelState,
    ) -> dict[str, DestinationResult]:
        """Generate attraction recommendations and update the state.

        Args:
            state: Current travel planning state.

        Returns:
            dict: State update containing destination recommendations.
        """
        result = destination_agent.run(state["travel_request"])

        return {"destination_result": result}

    def itinerary_node(state: TravelState) -> dict[str, Itinerary]:
        """Generate a travel itinerary and update the state.

        Args:
            state: Current travel planning state.

        Returns:
            dict: State update containing the generated itinerary.

        Raises:
            ValueError: If destination recommendations are missing.
        """
        destination_result = state.get("destination_result")

        if destination_result is None:
            raise ValueError("Destination recommendations are missing")

        result = itinerary_agent.run(
            request=state["travel_request"],
            destination_result=destination_result,
        )

        return {"itinerary": result}

    graph = StateGraph(TravelState)

    graph.add_node("destination", destination_node)
    graph.add_node("itinerary", itinerary_node)

    graph.add_edge(START, "destination")
    graph.add_edge("destination", "itinerary")
    graph.add_edge("itinerary", END)

    return graph.compile()
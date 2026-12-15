from pydantic import BaseModel, ConfigDict, Field


class TravelRequest(BaseModel):
    """Represent user requirements for a planned trip.

    Attributes:
        destination: Target travel destination.
        duration_days: Number of days planned for the trip.
        budget: Total available budget for the trip.
        currency: Currency used for the travel budget.
        travelers: Number of people traveling.
        interests: Preferred activities and interests.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    destination: str = Field(min_length=1)
    duration_days: int = Field(ge=1)
    budget: float = Field(gt=0)
    currency: str = Field(default="PLN", pattern=r"^[A-Z]{3}$")
    travelers: int = Field(default=1, ge=1)
    interests: list[str] = Field(default_factory=list)


class Attraction(BaseModel):
    """Represent a recommended tourist attraction.

    Attributes:
        name: Name of the attraction.
        description: Short description of the attraction.
        category: Category of the attraction.
        indoor: Whether the attraction is located indoors.
    """

    name: str
    description: str
    category: str
    indoor: bool


class DestinationResult(BaseModel):
    """Represent attraction recommendations for a destination.

    Attributes:
        destination: Analyzed travel destination.
        attractions: List of recommended tourist attractions.
    """

    destination: str
    attractions: list[Attraction]


class DayPlan(BaseModel):
    """Represent a travel plan for a single day.

    Attributes:
        day: Sequential number of the travel day.
        attractions: Names of attractions scheduled for the day.
        notes: Additional recommendations for the day.
    """

    day: int = Field(ge=1)
    attractions: list[str]
    notes: str


class Itinerary(BaseModel):
    """Represent a complete travel itinerary.

    Attributes:
        destination: Target travel destination.
        days: Daily plans for the entire trip.
    """

    destination: str
    days: list[DayPlan] = Field(min_length=1)
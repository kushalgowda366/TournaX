from pydantic import BaseModel, ConfigDict


class TournamentCreate(BaseModel):
    name: str
    sport: str
    format: str


class TournamentResponse(BaseModel):
    id: int
    name: str
    sport: str
    format: str

    model_config = ConfigDict(from_attributes=True)


class TeamCreate(BaseModel):
    name: str


class TeamResponse(BaseModel):
    id: int
    name: str
    tournament_id: int

    model_config = ConfigDict(from_attributes=True)
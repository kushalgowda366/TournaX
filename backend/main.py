from fastapi import FastAPI, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

import models
import schemas

from database import engine, get_db

app = FastAPI(
    title="TournaX API",
    description="Smart Sports Tournament Management System",
    version="1.0.0"
)

models.Base.metadata.create_all(bind=engine)


# PROMETHEUS METRICS
REQUEST_COUNT = Counter(
    "tournax_requests_total",
    "Total number of HTTP requests",
    ["method", "status_code"]
)

REQUEST_LATENCY = Histogram(
    "tournax_request_latency_seconds",
    "HTTP request processing time"
)


# MONITORING MIDDLEWARE
@app.middleware("http")
async def monitor_requests(request: Request, call_next):

    if request.url.path == "/metrics":
        return await call_next(request)

    with REQUEST_LATENCY.time():
        response = await call_next(request)

    REQUEST_COUNT.labels(
        method=request.method,
        status_code=str(response.status_code)
    ).inc()

    return response


# PROMETHEUS METRICS ENDPOINT
@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/")
def home():
    return {"message": "Welcome to TournaX!"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# CREATE TOURNAMENT
@app.post("/tournaments", response_model=schemas.TournamentResponse)
def create_tournament(
    tournament: schemas.TournamentCreate,
    db: Session = Depends(get_db)
):
    new_tournament = models.Tournament(
        name=tournament.name,
        sport=tournament.sport,
        format=tournament.format
    )

    db.add(new_tournament)
    db.commit()
    db.refresh(new_tournament)

    return new_tournament


# GET ALL TOURNAMENTS
@app.get("/tournaments", response_model=list[schemas.TournamentResponse])
def get_tournaments(db: Session = Depends(get_db)):
    return db.query(models.Tournament).all()


# GET ONE TOURNAMENT
@app.get("/tournaments/{tournament_id}")
def get_tournament(tournament_id: int, db: Session = Depends(get_db)):
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if tournament is None:
        raise HTTPException(status_code=404, detail="Tournament not found")

    return tournament


# ADD TEAM
@app.post(
    "/tournaments/{tournament_id}/teams",
    response_model=schemas.TeamResponse
)
def add_team(
    tournament_id: int,
    team: schemas.TeamCreate,
    db: Session = Depends(get_db)
):
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if tournament is None:
        raise HTTPException(status_code=404, detail="Tournament not found")

    new_team = models.Team(
        name=team.name,
        tournament_id=tournament_id
    )

    db.add(new_team)
    db.commit()
    db.refresh(new_team)

    return new_team


# GET TEAMS IN A TOURNAMENT
@app.get(
    "/tournaments/{tournament_id}/teams",
    response_model=list[schemas.TeamResponse]
)
def get_teams(tournament_id: int, db: Session = Depends(get_db)):
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if tournament is None:
        raise HTTPException(status_code=404, detail="Tournament not found")

    return db.query(models.Team).filter(
        models.Team.tournament_id == tournament_id
    ).all()
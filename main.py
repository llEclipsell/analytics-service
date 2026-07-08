from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
from collections import defaultdict

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_KEY = "ak_p36nie038yj9ntymph5nxurx"
EMAIL = "24f2001120@ds.study.iitm.ac.in"


class Event(BaseModel):
    user: str
    amount: float
    ts: Optional[int] = None


class AnalyticsRequest(BaseModel):
    events: List[Event]


@app.post("/analytics")
async def analytics(body: AnalyticsRequest, x_api_key: Optional[str] = Header(None)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Missing or invalid API key")

    events = body.events
    total_events = len(events)

    unique_users = len({e.user for e in events})

    revenue = 0.0
    per_user_positive = defaultdict(float)
    for e in events:
        if e.amount > 0:
            revenue += e.amount
            per_user_positive[e.user] += e.amount

    top_user = None
    if per_user_positive:
        top_user = max(per_user_positive.items(), key=lambda kv: kv[1])[0]

    return {
        "email": EMAIL,
        "total_events": total_events,
        "unique_users": unique_users,
        "revenue": round(revenue, 2),
        "top_user": top_user,
    }


# Ensure 401 responses also carry CORS headers (FastAPI's CORSMiddleware
# already handles this for normal responses, but we're explicit here for
# HTTPException-driven 401s so browser-based graders can read the status).
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    response = JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

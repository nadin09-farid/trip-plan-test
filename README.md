# KEMET Trip Planning Engine (example)

A small, working example of the Trip Planning engine from the KEMET AI blueprint.

Blueprint flow: Candidate places -> budget + hours constraints -> optimize stops / timing

| Blueprint step | File |
|---|---|
| Candidate places | `app/services/selection.py` |
| Budget + hours constraints | `app/services/selection.py` (budget, window) and `planner.py` (opening hours as time windows) |
| Optimize stops / timing | `app/services/planner.py` (OR-Tools) |
| Travel times | `app/services/travel_time.py` |

## Folder structure

```
kemet_trip/
├── app/
│   ├── main.py                  # creates the FastAPI app
│   ├── schemas.py               # Pydantic models: request, response, Place
│   ├── timeutil.py              # "HH:MM" <-> minutes
│   ├── api/trips.py             # POST /trips/generate (HTTP only, no logic)
│   ├── services/
│   │   ├── trip_service.py      # connects the steps in order
│   │   ├── selection.py         # which places may enter the plan
│   │   ├── planner.py           # OR-Tools: order, days, times
│   │   └── travel_time.py       # minutes between places (swappable)
│   └── data/places.py           # sample places (illustrative data)
├── streamlit_app.py             # test screen (talks to the API)
├── run_all.sh / run_all.bat     # start API + screen together
├── tests/test_trip_planning.py  # budget, opening hours, feasibility, API
├── demo.py                      # run the planner without a server
└── requirements.txt
```

## Run the whole app

Open a terminal in the project folder (`kemet_trip`).

**Once: create an environment and install**

```
python -m venv venv
source venv/bin/activate        # Mac / Linux
venv\Scripts\activate           # Windows
pip install -r requirements.txt
```

**Option A: one command**

```
./run_all.sh                    # Mac / Linux
run_all.bat                     # Windows
```

**Option B: two terminals (easier to understand)**

```
# Terminal 1: the backend (API)
uvicorn app.main:app --reload --port 8000

# Terminal 2: the test screen
streamlit run streamlit_app.py
```

Then open:
- Test screen: http://localhost:8501
- API documentation (try requests in the browser): http://localhost:8000/docs

**Other commands**

```
python demo.py                  # print a plan in the terminal, no server
pytest                          # run the tests
```

Example request without the screen:

```
curl -X POST localhost:8000/trips/generate -H "Content-Type: application/json" \
  -d '{"city":"Cairo","days":2,"budget_egp":1200,"interests":["islamic","history"]}'
```

## What is a stand-in (replace later)

- `data/places.py`: sample data with approximate coordinates, illustrative prices and hours. Replace with a PostgreSQL / PostGIS repository.
- `HaversineTravelTime`: estimates minutes from straight-line distance. Replace with a class that calls the Google Routes API (computeRouteMatrix) and caches in Redis. Same `matrix()` method, so the planner does not change.
- `score_place`: simple interest matching. Later the score can come from the Recommendation engine.
- `budget_egp` covers ticket prices only (not transport or food).

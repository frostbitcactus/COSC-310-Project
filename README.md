# COSC-310-Project

**Team:** PAKD Lunch

## Requirements

Python 3.14 is required.

Check your installed version with `python3.14 --version` on Mac/Linux or `py -3.14 --version` on Windows.

## Setup

Clone the repository and enter the project folder:

```bash
git clone https://github.com/frostbitcactus/COSC-310-Project.git
cd COSC-310-Project
```

Create and activate a virtual environment using the commands for your operating system.

**Mac/Linux:**

```bash
python3.14 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 . With the application running, open http://127.0.0.1:8000/docs to view and try the API endpoints.

## API endpoints

Add the paths that work in the final application before submission:

- `GET [/health]` — checks that the application is running.
- `GET [/restaurants]` — retrieves the restaurants.
- `GET [/restaurants/{id}]` — retrieves a specific restaurant using its unique ID.

## Run the tests

Add the command after the team has run and verified it from a clean setup:

```bash
[verified test command]
```

## Repository structure

- `app/main.py` creates the FastAPI app and connects the routes.
- `app/routes/` defines the API endpoints.
- `app/services/` handles restaurant operations and business rules.
- `app/repositories/` reads restaurant data from storage.
- `app/schemas/` defines the shape of restaurant data.
- `app/core/` holds configuration, including the restaurant data path.
- `data/restaurants.json` contains the representative restaurant data.
- `tests/` contains the automated tests.

# ✈️ TripWise AI

TripWise AI is an AI-powered travel planning application that generates personalized travel itineraries based on the user's travel preferences.

It uses Google Gemini to create customized day-by-day travel plans according to budget, destination, duration, travel style, interests, food preferences, accommodation, mobility needs, and more.

## 🌐 Live Demo

👉 [Try TripWise AI](https://tripwiseai-395drzz9nn6ypzemqoz93i.streamlit.app/)

## Features

- **Personalised itineraries** based on budget, purpose, travel style, diet, interests and mobility needs
- **Group planning** with total and per-person costs
- **Preferences** for cuisines, hotel amenities and hidden gems
- **Weather forecast** for trip dates within about 16 days, used while planning
- **Travel comparison** of flight, train, bus and cab with expected fares
- **Budget check** with a cost breakdown and an over-budget warning
- **Refine** the current itinerary in plain language
- **PDF download** of the plan
- **Model fallback** when a Gemini model is busy or has reached its limit

## Screenshots

![Home](assets/home.png)
![Preferences](assets/preferences.png)
![Itinerary](assets/itinerary.png)

## Tech stack

Python 3.11, Streamlit, Google Gemini (`google-genai`), Pydantic, python-dotenv, Open-Meteo, fpdf2

## How it works

1. The form inputs are validated as a Pydantic `TripPreferences` object.
2. The forecast is fetched from Open-Meteo.
3. Gemini first gathers destination ideas, then writes the itinerary using them.
4. Travel comparison uses Google Search grounding, with a fallback to model estimates.
5. The budget check asks Gemini for structured costs, and Python totals them.

## Project structure

```
assets/                 Screenshots
app.py                  Streamlit interface
utils/
  trip_planner.py       Prompts, itinerary and refine
  travel_options.py     Travel mode comparison
  weather.py            Weather forecast
  budget.py             Cost estimate and budget parsing
  pdf_export.py         PDF creation
requirements.txt        Dependencies
.env.example            Environment variable template
```

## Run locally (Windows PowerShell)

```powershell
git clone https://github.com/utkarsh8819-bit/Tripwise_AI.git
cd Tripwise_AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your Gemini API key to `.env` as `GOOGLE_API_KEY`, then run:

```powershell
python -m streamlit run app.py
```

## Limitations

- Fares and costs are AI estimates, not quoted prices.
- Seat, ticket and hotel availability are not checked.
- Places, timings and prices suggested by AI should be verified before travel.
- The PDF shows `₹` as `Rs.` and cannot display Hindi script.
- Open-Meteo's free service is for non-commercial use.

## Planned improvements

- Caching
- Map view
- Regenerating a single day
- Saved trips
# ✈️ TripWise AI

**An AI travel planner that turns a few preferences into a weather-aware, budget-checked, day-by-day itinerary.**

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-App-red) ![Gemini](https://img.shields.io/badge/Google-Gemini-8E75B2) ![Pydantic](https://img.shields.io/badge/Pydantic-Validation-e92063)

## 🌐 Live Demo

👉 **[Try TripWise AI](https://tripwiseai-395drzz9nn6ypzemqoz93i.streamlit.app/)**

## 🚀 Features

| Feature | What you get |
|---|---|
| 🗺️ Personalized itineraries | Day-by-day plans based on budget, travel style, diet, interests and mobility |
| 👥 Group planning | Total and per-person costs |
| 🌦️ Weather-aware planning | Trip forecast (up to about 16 days ahead) that shapes the activities |
| 🚆 Travel comparison | Flight, train, bus and cab with AI-estimated fares |
| 💰 Budget check | Cost breakdown with an over-budget warning |
| ✨ Natural-language refinement | Say what to change and the current plan is edited |
| 📄 PDF export | Download and share the itinerary |

## 🧠 Engineering Highlights

- **Chained LLM workflow:** destination research feeds the itinerary prompt.
- **Structured output:** costs are returned in a Pydantic schema, and totals are calculated in Python.
- **Grounded search:** travel comparison uses Google Search, falling back to model estimates when unavailable.
- **Model fallback:** switches Gemini models on rate limits or overload.
- **External API integration:** live forecast data from Open-Meteo is added to the prompt.

## 🏗️ Architecture

```mermaid
flowchart TD
    A[User preferences] --> B[Pydantic validation]
    B --> C[Open-Meteo forecast]
    C --> D[Gemini: destination research]
    D --> E[Gemini: itinerary]
    E --> F[Refine / Budget check / PDF]
    B --> G[Travel comparison with Google Search]
```

## 📸 Screenshots

![Home](assets/home.png)
![Preferences](assets/preferences.png)
![Itinerary](assets/itinerary.png)

## 🛠️ Tech Stack

Python, Streamlit, Google Gemini API, Pydantic, Open-Meteo, fpdf2, python-dotenv

## 📁 Project Structure

```text
Tripwise_AI/
├── assets/                  # Screenshots
├── utils/
│   ├── trip_planner.py      # Prompts, itinerary, refinement
│   ├── travel_options.py    # Travel mode comparison
│   ├── weather.py           # Weather forecast
│   ├── budget.py            # Cost estimation
│   └── pdf_export.py        # PDF generation
├── app.py                   # Streamlit UI
├── .env.example
└── requirements.txt
```

## ⚙️ Run Locally

```powershell
git clone https://github.com/utkarsh8819-bit/Tripwise_AI.git
cd Tripwise_AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# add your GOOGLE_API_KEY to .env
python -m streamlit run app.py
```
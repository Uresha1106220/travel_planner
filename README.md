# WanderPlan AI - Intelligent Travel Itinerary & Budget Planner

WanderPlan AI is an interactive, premium travel planning dashboard. It dynamically constructs multi-day vacation schedules based on user preferences (destination, duration, travel style, and budget limit). The application features integrated mapping (Leaflet.js & OpenStreetMap) with sequential routing polylines, real-time budget distribution charts, and localized smart travel advisories.

## Key Features
- **Procedural Itinerary Engine**: Generates customized morning/afternoon/evening schedules. Includes pre-curated geo-data for Paris, Tokyo, London, Rome, and NYC, with a fallback hash-based random generator for any custom destination globally.
- **Interactive Routing Map**: Uses Leaflet.js to plot coordinate marker pins for each scheduled attraction and draws dashed routing polylines connecting daily paths.
- **Budget Allocation Visualizer**: Doughnut chart (Chart.js) breaking down estimates (lodging, dining, activities, transport) compared to budget caps.
- **Travel Advisory Bulletins**: Displays custom warnings, tipping guides, transportation advice, and localized seasonal weather forecasts.
- **Dynamic Scroll Timelines**: Day-by-day tab selector buttons containing structured timeline activity nodes and custom "Show on Map" focus controls.

## Technology Stack
- **Backend**: Python, FastAPI.
- **Frontend**: HTML5, Vanilla CSS3 (responsive grid, slider adjustments, tabs layout), JavaScript, Leaflet.js (Map library), Chart.js (Budget gauge).

## Getting Started

### Prerequisites
- Python 3.8 or higher installed.

### Setup Instructions
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the FastAPI development server:
   ```bash
   uvicorn main:app --reload
   ```
4. Open your browser and go to:
   ```text
   http://127.0.0.1:8000
   ```
5. View API docs:
   ```text
   http://127.0.0.1:8000/docs
   ```

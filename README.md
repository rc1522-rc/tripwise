
# TripWise

TripWise is a travel planning and destination recommendation application that I developed for my Python programming class.

The goal of the application is to help users compare travel destinations based on more than just price. It considers estimated travel costs, personal interests, historical weather, travel convenience, and trip pace.

## Features

- Calculates estimated trip costs per person.
- Divides shared hotel and transportation expenses.
- Allows users to change their budget and group size.
- Allows users to enter estimated expenses for different trips.
- Retrieves historical weather data using Open-Meteo.
- Uses a weighted scoring system to compare destinations.
- Recommends the best overall destination.
- Recommends the best destination within the user's budget.
- Handles invalid form inputs and unavailable weather data.
- Provides budget-saving suggestions for trips that exceed the user's budget.
- Includes a simple itinerary planner for organizing up to five days of activities.
- Calculates estimated activity spending for the itinerary.

## How the Application Works

Users enter their budget, number of travelers, travel month, preferred temperature, and importance ratings for different factors.

The application compares Tokyo, Bangkok, and Barcelona using sample travel information that users can edit.

It calculates the total cost per person, assigns ratings to each destination, and uses a weighted scoring system to recommend a trip.

The weather information comes from Open-Meteo's Historical Weather API. For this version, the program uses the first seven days of the selected month in 2025.

These historical observations are not future weather forecasts or representative multi-year climate averages.

## Installation Instructions

1. Download or clone this repository from GitHub.
2. Open the project folder in VS Code.
3. Open a terminal in the project folder.
4. Create an Anaconda environment:

    conda create -n tripwise python=3.11

5. Activate the environment:

    conda activate tripwise

6. Install the required packages:

    python -m pip install -r requirements.txt

## Running the Application

In the project folder, run:

    flask --app app run

Then open the following address in a web browser:

http://127.0.0.1:5000

The itinerary planner can be accessed by clicking
"Itinerary planner" in the website navigation,
or by visiting:

http://127.0.0.1:5000/itinerary

To stop the application, press Control + C in the terminal.

## Running Tests

With the Anaconda environment activated, run:

    python -m pytest

The tests check the trip calculations, affordability ratings, weather scoring rules, recommendations, homepage, and invalid form inputs.

GitHub Actions also runs the tests automatically when changes are pushed to the repository.

## Data Sources

Historical weather information is retrieved from Open-Meteo:

https://open-meteo.com/en/docs/historical-weather-api

The application does not require an API key.

Travel expenses are manually entered estimates rather than live flight or hotel prices. Some destination ratings are sample ratings.

## Security

The application does not require users to create accounts or enter passwords.

User inputs are checked to make sure they are within acceptable ranges.

The program does not save user information in a database.

Sensitive files such as .env are excluded through .gitignore.

## Project Files

- app.py: Flask routes and form processing
- tripwise.py: Travel data, calculations, and weather functions
- templates/: HTML pages
- static/style.css: Website styling
- tests/: Automated tests
- requirements.txt: Python dependencies
- .github/workflows/tests.yml: GitHub Actions configuration
- templates/itinerary.html: Daily itinerary form and results

## Limitations and Future Improvements

The itinerary planner currently supports up to five days of activities. It calculates a separate activity estimate, but this amount is not automatically added to the main trip budget.

The application does not save itinerary information after the user leaves the page.

In the future, I would like to add more destinations, compare multiple years of historical weather data, allow users to save their plans, and provide more detailed group expense tracking.

## Development Process

I built the project individually, starting with a Google Colab prototype for the original project proposal. I coded out what I needed to have on VS code via Colab and transferred the code during development.

I then moved the calculations into a Python module, created automated tests, and developed the Flask website. I also transferred my readme instructions from Colab to vs code near the end of my development process.

I used GitHub Desktop for version control and GitHub Actions for automated testing.
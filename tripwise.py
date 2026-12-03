
"""Functions for the TripWise travel planner."""

import requests

# Example travel data from my original project proposal

DESTINATIONS = [
    {
        "name": "Tokyo",
        "slug": "tokyo",
        "flight": 850,
        "hotel": 2000,
        "food": 300,
        "transportation": 600,
        "activities": 250,
        "interests": 5,
        "convenience": 3,
        "pace": 3,
        "latitude": 35.68,
        "longitude": 139.69
    },
    {
        "name": "Bangkok",
        "slug": "bangkok",
        "flight": 1050,
        "hotel": 1200,
        "food": 180,
        "transportation": 500,
        "activities": 180,
        "interests": 4,
        "convenience": 2,
        "pace": 4,
        "latitude": 13.75,
        "longitude": 100.50
    },
    {
        "name": "Barcelona",
        "slug": "barcelona",
        "flight": 650,
        "hotel": 2000,
        "food": 300,
        "transportation": 600,
        "activities": 250,
        "interests": 4,
        "convenience": 4,
        "pace": 4,
        "latitude": 41.39,
        "longitude": 2.17
    }
]


# Expense fields for the website
EXPENSES = [
    ("flight", "Flight per person"),
    ("hotel", "Hotel total for group"),
    ("food", "Food per person"),
    ("transportation", "Transportation total for group"),
    ("activities", "Activities per person")
]


# Factors used in the recommendation system
FACTORS = [
    ("affordability", "Affordability", 5),
    ("interests", "Interests and activities", 5),
    ("weather", "Weather", 3),
    ("convenience", "Travel convenience", 2),
    ("pace", "Trip pace", 2)
]


# Months for the travel planning form
MONTHS = [
    (1, "January"),
    (2, "February"),
    (3, "March"),
    (4, "April"),
    (5, "May"),
    (6, "June"),
    (7, "July"),
    (8, "August"),
    (9, "September"),
    (10, "October"),
    (11, "November"),
    (12, "December")
]


def cost_per_person(trip, travelers):
    """Calculate total trip cost per person."""

    shared = trip["hotel"] + trip["transportation"]

    individual = (
        trip["flight"]
        + trip["food"]
        + trip["activities"]
    )

    total = shared / travelers + individual

    return round(total, 2)


def affordability_rating(cost, budget):
    """Calculate affordability rating from 1 to 5."""

    if cost <= budget * 0.8:
        return 5

    elif cost <= budget * 0.9:
        return 4

    elif cost <= budget:
        return 3

    elif cost <= budget * 1.1:
        return 2

    else:
        return 1


def weather_rating(average_high, total_rain, preferred_temperature):
    """Calculate weather rating based on user preferences."""

    difference = abs(average_high - preferred_temperature)

    if difference <= 5:
        score = 5

    elif difference <= 10:
        score = 4

    elif difference <= 15:
        score = 3

    else:
        score = 1

    if total_rain > 2 and score > 1:
        score = score - 1

    return score


def overall_score(trip, weights, include_weather):
    """Calculate the weighted destination score."""

    points = (
        trip["affordability_rating"] * weights["affordability"]
        + trip["interests"] * weights["interests"]
        + trip["convenience"] * weights["convenience"]
        + trip["pace"] * weights["pace"]
    )

    total_weight = (
        weights["affordability"]
        + weights["interests"]
        + weights["convenience"]
        + weights["pace"]
    )

    if include_weather:

        points = points + trip["weather_rating"] * weights["weather"]

        total_weight = total_weight + weights["weather"]

    return round(points / total_weight, 2)


def get_weather(trip, month):
    """Get historical weather from Open-Meteo."""

    date_prefix = "2025-" + str(month).zfill(2)

    parameters = {
        "latitude": trip["latitude"],
        "longitude": trip["longitude"],
        "start_date": date_prefix + "-01",
        "end_date": date_prefix + "-07",
        "daily": "temperature_2m_max,precipitation_sum",
        "temperature_unit": "fahrenheit",
        "precipitation_unit": "inch",
        "timezone": "auto"
    }

    url = "https://archive-api.open-meteo.com/v1/archive"

    try:
        response = requests.get(url, params=parameters, timeout=10)

        if response.status_code != 200:
            return None

        data = response.json()

        temperatures = data["daily"]["temperature_2m_max"]
        rainfall = data["daily"]["precipitation_sum"]

        if not temperatures or not rainfall:
            return None

        if None in temperatures or None in rainfall:
            return None

        average_high = sum(temperatures) / len(temperatures)
        total_rain = sum(rainfall)

        return {
            "average_high": round(average_high, 1),
            "total_rain": round(total_rain, 2)
        }

    except (requests.exceptions.RequestException, KeyError, TypeError, ValueError):
        return None


def score_for_sort(trip):
    """Return a trip's score for sorting."""

    return trip["score"]


def recommend_trips(trips, budget):
    """Rank trips and find the best affordable option."""

    trips.sort(key=score_for_sort, reverse=True)

    best_overall = trips[0]
    best_affordable = None

    for trip in trips:

        if trip["cost"] <= budget:
            best_affordable = trip
            break

    return best_overall, best_affordable


def savings_options(trip, budget, travelers):
    """Show ways an over-budget trip could fit the budget."""

    extra = round(trip["cost"] - budget, 2)
    options = []

    if extra <= 0:
        return options

    if trip["flight"] >= extra:
        options.append(
            "Reduce the flight estimate by $%.2f per person." % extra
        )

    hotel_savings = round(extra * travelers, 2)

    if trip["hotel"] >= hotel_savings:
        options.append(
            "Or reduce the total group hotel estimate by $%.2f." % hotel_savings
        )

    if len(options) == 0:
        options.append(
            "Look for a total of $%.2f in savings per person across expenses." % extra
        )

    return options

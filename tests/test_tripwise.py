
"""Tests for the TripWise calculations."""

from tripwise import (
    DESTINATIONS,
    cost_per_person,
    affordability_rating,
    weather_rating,
    overall_score,
    recommend_trips,
    savings_options
)


def test_trip_costs():
    assert cost_per_person(DESTINATIONS[0], 4) == 2050
    assert cost_per_person(DESTINATIONS[1], 4) == 1835
    assert cost_per_person(DESTINATIONS[2], 4) == 1850


def test_one_traveler():
    assert cost_per_person(DESTINATIONS[0], 1) == 4000


def test_affordability():
    assert affordability_rating(1600, 2000) == 5
    assert affordability_rating(2050, 2000) == 2
    assert affordability_rating(2500, 2000) == 1


def test_weather_rating():
    assert weather_rating(75, 0, 75) == 5
    assert weather_rating(75, 3, 75) == 4
    assert weather_rating(95, 0, 75) == 1


def test_weighted_score():

    weights = {
        "affordability": 5,
        "interests": 5,
        "weather": 3,
        "convenience": 2,
        "pace": 2
    }

    trip = {
        "affordability_rating": 5,
        "interests": 5,
        "weather_rating": 5,
        "convenience": 5,
        "pace": 5
    }

    assert overall_score(trip, weights, True) == 5
    assert overall_score(trip, weights, False) == 5


def test_recommendations():

    trips = [
        {"name": "A", "cost": 2100, "score": 4.8},
        {"name": "B", "cost": 1800, "score": 4.2},
        {"name": "C", "cost": 1700, "score": 3.1}
    ]

    best, affordable = recommend_trips(trips, 2000)

    assert best["name"] == "A"
    assert affordable["name"] == "B"


def test_none_within_budget():

    trips = [
        {"name": "A", "cost": 2100, "score": 4.8}
    ]

    best, affordable = recommend_trips(trips, 1800)

    assert best["name"] == "A"
    assert affordable is None


def test_savings_options():

    tokyo = DESTINATIONS[0].copy()

    tokyo["cost"] = cost_per_person(tokyo, 4)

    suggestions = savings_options(tokyo, 2000, 4)

    assert len(suggestions) == 2
    assert "$50.00" in suggestions[0]
    assert "$200.00" in suggestions[1]

    assert savings_options(tokyo, 2100, 4) == []


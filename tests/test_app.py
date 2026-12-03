
"""Tests for the TripWise Flask website."""

from app import app


def test_home_page():

    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"TripWise" in response.data
    assert b"Compare my trips" in response.data


def test_invalid_form():

    client = app.test_client()

    response = client.post(
        "/",
        data={"travelers": "not-a-number"}
    )

    assert response.status_code == 400
    assert b"Please enter valid numbers" in response.data


def test_negative_budget():

    client = app.test_client()

    response = client.post(
        "/",
        data={
            "travelers": "4",
            "budget": "-10",
            "month": "6",
            "temperature": "75"
        }
    )

    assert response.status_code == 400
    assert b"Please enter valid numbers" in response.data


def test_itinerary_page():

    client = app.test_client()

    response = client.get("/itinerary")

    assert response.status_code == 200
    assert b"Create itinerary" in response.data


def test_valid_itinerary():

    client = app.test_client()

    response = client.post(
        "/itinerary",
        data={
            "destination": "Tokyo",
            "days": "2",
            "activity_1": "Museum and lunch",
            "cost_1": "25",
            "activity_2": "Walking tour",
            "cost_2": "15"
        }
    )

    assert response.status_code == 200
    assert b"Museum and lunch" in response.data
    assert b"$40.00" in response.data


def test_invalid_itinerary():

    client = app.test_client()

    response = client.post(
        "/itinerary",
        data={
            "destination": "Tokyo",
            "days": "2",
            "activity_1": "Museum",
            "cost_1": "-25",
            "activity_2": "Walking tour",
            "cost_2": "15"
        }
    )

    assert response.status_code == 400



def test_valid_comparison(monkeypatch):

    from tripwise import DESTINATIONS, EXPENSES, FACTORS

    def sample_weather(trip, month):
        return {"average_high": 75, "total_rain": 0}

    monkeypatch.setattr("app.get_weather", sample_weather)

    form = {
        "travelers": "4",
        "budget": "2000",
        "month": "6",
        "temperature": "75"
    }

    for factor, label, default in FACTORS:
        form[factor] = str(default)

    for trip in DESTINATIONS:

        for field, label in EXPENSES:
            form[trip["slug"] + "_" + field] = str(trip[field])

        form[trip["slug"] + "_interests"] = str(
            trip["interests"]
        )

    client = app.test_client()

    response = client.post("/", data=form)

    assert response.status_code == 200
    assert b"Your destination comparison" in response.data
    assert b"Barcelona" in response.data
    assert b"Ways to get closer to your budget" in response.data

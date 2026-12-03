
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

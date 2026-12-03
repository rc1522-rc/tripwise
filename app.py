
"""Flask website for TripWise."""

from flask import Flask, render_template, request

from tripwise import (
    DESTINATIONS,
    EXPENSES,
    FACTORS,
    MONTHS,
    cost_per_person,
    affordability_rating,
    weather_rating,
    overall_score,
    get_weather,
    recommend_trips,
    savings_options
)

app = Flask(__name__)


def valid_number(number, minimum, maximum):
    """Check if a number is within the allowed range."""

    return minimum <= number <= maximum


@app.route("/", methods=["GET", "POST"])
def index():
    """Display the form or calculate trip recommendations."""

    if request.method == "POST":

        try:
            travelers = int(request.form.get("travelers", ""))
            budget = float(request.form.get("budget", ""))
            month = int(request.form.get("month", ""))
            preferred_temperature = float(
                request.form.get("temperature", "")
            )

            # Check basic user inputs

            if not valid_number(travelers, 1, 25):
                raise ValueError

            if not valid_number(budget, 1, 100000):
                raise ValueError

            if not valid_number(month, 1, 12):
                raise ValueError

            if not valid_number(preferred_temperature, -30, 125):
                raise ValueError

            # Collect user importance weights

            weights = {}

            for factor, label, default in FACTORS:

                weights[factor] = int(
                    request.form.get(factor, "")
                )

                if not valid_number(weights[factor], 1, 5):
                    raise ValueError

            # Collect estimated costs for each destination

            trips = []

            for destination in DESTINATIONS:

                trip = destination.copy()

                for field, label in EXPENSES:

                    field_name = trip["slug"] + "_" + field

                    trip[field] = float(
                        request.form.get(field_name, "")
                    )

                    if not valid_number(trip[field], 0, 100000):
                        raise ValueError

                trip["interests"] = int(
                    request.form.get(
                        trip["slug"] + "_interests", ""
                    )
                )

                if not valid_number(trip["interests"], 1, 5):
                    raise ValueError

                trip["cost"] = cost_per_person(
                    trip, travelers
                )

                trips.append(trip)

        except (ValueError, TypeError):

            return render_template(
                "index.html",
                destinations=DESTINATIONS,
                expenses=EXPENSES,
                factors=FACTORS,
                months=MONTHS,
                values=request.form,
                error="Please enter valid numbers in every field. Costs cannot be negative."
            ), 400

        # Retrieve historical weather data

        weather_available = True

        for trip in trips:

            trip["weather"] = get_weather(trip, month)

            if trip["weather"] is None:
                weather_available = False

        # Calculate destination scores

        for trip in trips:

            trip["affordability_rating"] = affordability_rating(
                trip["cost"], budget
            )

            if weather_available:

                trip["weather_rating"] = weather_rating(
                    trip["weather"]["average_high"],
                    trip["weather"]["total_rain"],
                    preferred_temperature
                )

            trip["score"] = overall_score(
                trip, weights, weather_available
            )

            trip["over_budget"] = round(
                max(0, trip["cost"] - budget), 2
            )


            trip["savings"] = savings_options(
                trip, budget, travelers
            )

        best_overall, best_affordable = recommend_trips(
            trips, budget
        )

        month_name = MONTHS[month - 1][1]

        return render_template(
            "results.html",
            trips=trips,
            travelers=travelers,
            budget=budget,
            month_name=month_name,
            best_overall=best_overall,
            best_affordable=best_affordable,
            weather_available=weather_available
        )

    # Display the homepage when users first visit the website

    return render_template(
        "index.html",
        destinations=DESTINATIONS,
        expenses=EXPENSES,
        factors=FACTORS,
        months=MONTHS,
        values={},
        error=None
    )


@app.route("/itinerary", methods=["GET", "POST"])
def itinerary():
    """Create a simple day-by-day activity plan."""

    if request.method == "POST":

        try:
            destination = request.form.get("destination", "")
            day_count = int(request.form.get("days", ""))

            names = []

            for trip in DESTINATIONS:
                names.append(trip["name"])

            if destination not in names or day_count < 1 or day_count > 5:
                raise ValueError

            plan = []
            total_cost = 0

            for day in range(1, day_count + 1):

                activity = request.form.get(
                    "activity_" + str(day), ""
                ).strip()

                cost = float(
                    request.form.get("cost_" + str(day), "")
                )

                if len(activity) == 0 or len(activity) > 100:
                    raise ValueError

                if not valid_number(cost, 0, 10000):
                    raise ValueError

                plan.append({
                    "day": day,
                    "activity": activity,
                    "cost": cost
                })

                total_cost = total_cost + cost

        except (ValueError, TypeError):

            return render_template(
                "itinerary.html",
                destinations=DESTINATIONS,
                values=request.form,
                plan=None,
                error="Enter a destination, 1-5 days, and an activity and valid cost for each chosen day."
            ), 400

        return render_template(
            "itinerary.html",
            destinations=DESTINATIONS,
            values=request.form,
            plan=plan,
            destination=destination,
            total_cost=round(total_cost, 2),
            error=None
        )

    return render_template(
        "itinerary.html",
        destinations=DESTINATIONS,
        values={},
        plan=None,
        error=None
    )

if __name__ == "__main__":
    app.run(debug=True)

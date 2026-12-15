"""Smart Local Train Pass Optimizer.

Compares daily tickets with monthly, quarterly and annual local-train season
passes for Indian suburban routes, finds the break-even number of trips, and
recommends the cheapest option for a commuter's actual travel pattern.

How it works:
  - Single ticket vs season pass comparison
  - Break-even trips per month calculation
  - First class vs second class fare comparison
  - Savings projection over a year
  - Recommendation based on actual trip frequency

Notes and assumptions:
  - Demo data is built in, so the script runs with no input.
  - Rates, prices and factors are realistic estimates, not
    official tariffs; edit the constants to match your city.
  - Pure Python standard library; no packages to install.
  - Results are deterministic for the same inputs.

Run:  python3 smart_local_train_pass_optimizer.py
Author: Shabd Vyas - AI Engineer (https://shabdvyas.in)
"""
from dataclasses import dataclass
FARE_SLABS = {10:(5,50), 20:(10,95), 30:(15,140), 40:(20,185),
              50:(25,230), 60:(30,275), 80:(40,365), 100:(50,455)}


@dataclass
class Commute:
    distance_km: float
    trips_per_week: int = 10
    weeks_per_year: int = 48
    travel_class: str = "second"


class PassOptimizer:
    PASS_MULTIPLIERS = {"monthly":30, "quarterly":80, "half_yearly":150, "annual":280}

    def single_fare(self, distance_km, travel_class="second"):
        for limit, (second, first) in sorted(FARE_SLABS.items()):
            if distance_km <= limit:
                return first if travel_class == "first" else second
        second, first = list(FARE_SLABS.values())[-1]
        return first if travel_class == "first" else second

    def pass_price(self, commute, period):
        return self.single_fare(commute.distance_km, commute.travel_class) * self.PASS_MULTIPLIERS[period]

    def annual_ticket_cost(self, commute):
        trips = commute.trips_per_week * commute.weeks_per_year
        return trips * self.single_fare(commute.distance_km, commute.travel_class), trips

    def annual_pass_cost(self, commute, period):
        per_year = {"monthly":12, "quarterly":4, "half_yearly":2, "annual":1}
        return self.pass_price(commute, period) * per_year[period]

    def break_even_trips(self, commute, period="monthly"):
        return self.pass_price(commute, period) / self.single_fare(commute.distance_km, commute.travel_class)

    def recommend(self, commute):
        ticket_cost, trips = self.annual_ticket_cost(commute)
        options = {"daily tickets": ticket_cost}
        for period in self.PASS_MULTIPLIERS:
            options[f"{period} pass"] = self.annual_pass_cost(commute, period)
        return min(options, key=options.get), options, trips


def main():
    print("=== Smart Local Train Pass Optimizer ===")
    scenarios = [Commute(18,10,travel_class="second"), Commute(35,12,travel_class="second"),
                 Commute(25,6,travel_class="first"), Commute(55,4,travel_class="second")]
    opt = PassOptimizer()
    for c in scenarios:
        fare = opt.single_fare(c.distance_km, c.travel_class)
        best, options, trips = opt.recommend(c)
        print(f"\n{c.distance_km} km, {c.travel_class} class, {c.trips_per_week} trips/week ({trips}/year), single Rs{fare}")
        for name, cost in sorted(options.items(), key=lambda x: x[1]):
            print(f"  {name:<16} Rs{cost}/year{' <- BEST' if name == best else ''}")
        print(f"  Break-even monthly pass: {opt.break_even_trips(c):.0f} one-way trips/month")
        saving = options["daily tickets"] - options[best]
        if saving > 0:
            print(f"  Saving vs daily tickets: Rs{saving}/year")
if __name__ == "__main__":
    main()

# transpocode

End-to-end public-bus ticketing analysis — seven days of real ticket-machine data turned into seven linked modules, cleaned in Python and visualized in Power BI, with route/stage geography mapped by a transportation-engineering partner.

---

## Project Overview

This project analyzes one week (01–07 September 2025) of raw ticket-machine exports from a public bus operator. Each ticket row captures the depot, fleet, route, trip, fare, passenger/luggage counts, schedule, and stage-level origin/destination for a single sale. Starting from that raw data, we built seven analytical modules — each with its own cleaned dataset and Power BI dashboard — covering demand, performance, revenue, timing, and network structure, plus a geospatial layer mapping routes and stages.

---

## Objectives

This project answers questions such as:

- Which routes and service types carry the highest passenger demand?
- How does performance compare across depots?
- Which trips are over/under-performing on load and revenue?
- Where do passengers board and alight most — which stages see the heaviest movement?
- How much revenue comes from fares vs. luggage, and how does it vary by route?
- How does demand shift by time of day and day of the week?
- What does the underlying route/service network actually look like?

---

## Dataset

**Source:** Daily ticket-machine exports, `Ticket-Data-2025-09-01.csv` … `Ticket-Data-2025-09-07.csv` (7 files, one per day).

**Columns:** `id, depot_code, depot, fleet_no, route_service_type, trip_no, ticket_no, time, ticket_type, source, destination, passenger_count, luggage_count, passenger_amount, luggage_amount, schedule_no, payment_type, direction, Trip_Origin, Trip_Destination, total_ticket_amount, KM, operating_days, from_stage, to_stage`

**Reference data:** `bus_stop_coordinates.xlsx`, `direction_and_stops.xlsx` — used for the stage/route-level geospatial work.

---

# Module A — Route-wise Passenger Demand
[![Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective
Identify which routes and service types carry the most passengers, and where demand is concentrated.

### Tasks Completed
- Parsed and cleaned 7 days of raw ticket exports with pandas.
- Aggregated passenger counts by route, service type, and day.
- Built a route-level demand table as the dashboard source.

### Dashboard Features
- Demand by route (ranked)
- Demand by service type
- Day-over-day route comparison

### Key Insights
- [Fill in after reviewing the dashboard — e.g. top 3 routes by volume, any surprising gaps]

---

# Module B — Depot-wise Performance
[![Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective
Compare operational and revenue performance across depots.

### Tasks Completed
- Grouped ticket data by `depot_code`/`depot`.
- Calculated per-depot passenger volume, revenue, and trip counts.

### Dashboard Features
- Depot KPI cards (passengers, revenue, trips)
- Depot comparison chart
- Fleet-level breakdown within depot

### Key Insights
- [Fill in — e.g. highest/lowest performing depot and why]

---

# Module C — Trip-wise Performance
[![Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective
Evaluate individual trips on load, revenue, and efficiency (revenue per KM).

### Tasks Completed
- Aggregated to trip level using `trip_no`, `schedule_no`, and `KM`.
- Derived revenue-per-KM and load-per-trip metrics.

### Dashboard Features
- Top/bottom trips by load and revenue
- Revenue-per-KM distribution
- Trip performance by route

### Key Insights
- [Fill in — e.g. underperforming trips worth rescheduling]

---

# Module D — Stage-wise Passenger Movement
[![Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective
Understand boarding and alighting patterns at the stage level (`from_stage`/`to_stage`).

### Tasks Completed
- Built an origin–destination table at stage granularity.
- Joined with `bus_stop_coordinates.xlsx` / `direction_and_stops.xlsx` for the map layer.

### Dashboard Features
- Boarding/alighting volume by stage
- Stage-to-stage flow
- Map view (geospatial partner contribution)

### Key Insights
- [Fill in — e.g. busiest boarding stages]

---

# Module E — Revenue & Fare Performance
[![Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective
Break down revenue by fare type, luggage charges, payment type, and route.

### Tasks Completed
- Split `total_ticket_amount` into `passenger_amount` vs `luggage_amount`.
- Aggregated by `payment_type` and `ticket_type`.

### Dashboard Features
- Revenue KPI cards (total, fare, luggage)
- Revenue by payment type
- Revenue by route/depot

### Key Insights
- [Fill in — e.g. share of revenue from luggage, cash vs. digital payment split]

---

# Module F — Temporal Passenger Demand
[![Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective
Analyze how demand shifts by time of day and day of the week.

### Tasks Completed
- Parsed the `time` column into hour-of-day buckets.
- Aggregated passenger counts by hour and by day across the 7-day window.

### Dashboard Features
- Hourly demand curve
- Day-of-week comparison
- Peak-hour identification by route

### Key Insights
- [Fill in — e.g. morning vs. evening peak patterns]

---

# Module G — Service & Route Structure
[![Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective
Map out the underlying route and service network — schedules, operating days, and service types.

### Tasks Completed
- Built a route/schedule reference table from `schedule_no`, `operating_days`, and `route_service_type`.

### Dashboard Features
- Route network overview
- Schedule/operating-days matrix
- Service-type distribution

### Key Insights
- [Fill in — e.g. how many distinct routes/schedules operate daily vs. weekly]

---

## Tools & Tech Stack
[![Python](https://img.shields.io/badge/Python-Pandas-blue?logo=python)]()
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboards-yellow?logo=powerbi)]()
[![Status](https://img.shields.io/badge/Status-In%20Progress-orange)]()

- **Python (pandas)** — ingestion, cleaning, and per-module dataset construction
- **Power BI Desktop** — one dashboard per module
- **Geospatial mapping** — route/stage visualization (in progress)

---

## Repository Structure

```
transpocode/
├── Python/                 # Cleaning & module-building scripts
├── Cleaned Datasets/
│   ├── Module_A/ … Module_G/
├── Power BI/
│   ├── Module_A/ … Module_G/
├── Reference Data/          # bus_stop_coordinates.xlsx, direction_and_stops.xlsx
├── Maps/                    # Geospatial partner's work
└── README.md
```

---

## Overall Project Outcome

[Fill in once all seven modules and the map layer are finished — one paragraph summarizing what the full analysis shows about the network as a whole.]

---

## Authors

**[Your name]** — BSc IT | Data cleaning, Python pipelines, Power BI dashboards

**[Partner's name]** — ME Transportation Engineering | Route & stage map visualization

Portfolio: https://transpocode.neocities.org/
Code: https://github.com/transpocode/data-of-realtime-transportation

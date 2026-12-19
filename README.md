# transpocode

End-to-end public-bus ticketing analysis — seven days of real ticket-machine data turned into seven linked modules, cleaned in Python and visualized in Power BI, with route/stage geography mapped by a transportation-engineering partner.

\---

## Project Overview

This project analyzes one week (01–07 September 2025) of raw ticket-machine exports from a public bus operator — roughly 7.3 million ticket rows across 33 depots and 802 distinct routes. Starting from that raw data, we built seven analytical modules — each with its own cleaned dataset and Power BI dashboard — covering demand, performance, revenue, timing, and network structure, plus a geospatial layer mapping routes and stages.

\---

## Objectives

This project answers questions such as:

* Which routes and service types carry the highest passenger demand?
* How does performance compare across depots?
* Which trips are over/under-performing on load and revenue?
* Where do passengers board and alight most — which stages see the heaviest movement?
* How much revenue comes from fares vs. luggage, and how does it vary by payment type?
* How does demand shift by time of day and day of the week?
* What does the underlying route/service network actually look like?

\---

## Dataset

**Source:** Daily ticket-machine exports, `Ticket-Data-2025-09-01.csv` … `Ticket-Data-2025-09-07.csv` (7 files, one per day), consolidated into \~7.3M cleaned rows and reconciled against a verified network total of **8,470,592 passengers**.

**Columns:** `id, depot\_code, depot, fleet\_no, route\_service\_type, trip\_no, ticket\_no, time, ticket\_type, source, destination, passenger\_count, luggage\_count, passenger\_amount, luggage\_amount, schedule\_no, payment\_type, direction, Trip\_Origin, Trip\_Destination, total\_ticket\_amount, KM, operating\_days, from\_stage, to\_stage`

**Reference data:** `bus\_stop\_coordinates.xlsx`, `direction\_and\_stops.xlsx` — used for the stage/route-level geospatial work.

**Known data-quality notes (apply across modules):**

* \~6.5% of recorded trips appear merged (spanning over 4 hours), slightly overstating per-trip averages.
* \~50% of tickets (4.24M passengers) carry no recorded alighting/destination stage.
* A 0.31% discrepancy exists between total ticket amount and the sum of its passenger + luggage components (\~23K rows affected).

\---

# Module A — Route-wise Passenger Demand

\[!\[Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective

Identify which routes and service types carry the most passengers, and where demand is concentrated.

### Tasks Completed

* Consolidated 7 days of raw ticketing CSVs into one cleaned dataset (\~7.3M rows), with date extracted from file names and route service types normalized (merging spelling variants like "A/C EV" and "A/C Ev").
* Calculated 5 KPIs: total ridership, average daily ridership, average passengers per trip, route ridership share (%), and daily ridership variation (CV %), reconciled against a verified network total of 8,470,592 passengers.
* Flagged and investigated a data-quality issue where \~6.5% of recorded trips appeared merged (spanning over 4 hours), noting the resulting slight overstatement in per-trip averages.

### Dashboard Features

* KPI cards for total ridership, average daily ridership, and average passengers per trip.
* Day-by-day line chart and table for ridership and trip efficiency trends.
* Bar charts for route ridership share and daily ridership variation (CV%) by service type, each category individually colored.
* Date slicer (Day 1–7) driving the day-level visuals; service-type breakdowns shown as fixed 7-day summaries.

### Key Insights

* Ordinary service accounts for roughly 71.5% of all network ridership, by far the dominant service type.
* Daily ridership rose steadily across the week, from \~1.18M to \~1.28M passengers per day.
* Smaller service types (A/C EV, Small Bus Ordinary) show far higher day-to-day variability (CV \~26–28%) than Ordinary (\~2.2%), suggesting less predictable demand on those routes.

\---

# Module B — Depot-wise Performance

\[!\[Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective

Compare operational and revenue performance across depots.

### Tasks Completed

* Aggregated ridership, revenue, trip counts, and route coverage across 33 depots, matching network totals to Module A (8,470,592 passengers) and Module C (105,150 trips).
* Derived true route identifiers from the direction field (route number + UP/DOWN), correcting an earlier assumption that no route-level field existed.
* Verified revenue consistency, finding a 0.31% discrepancy between total ticket amount and the sum of passenger + luggage amounts across \~23K rows.

### Dashboard Features

* KPI cards for network-wide ridership, revenue, average passengers per trip, and active routes.
* Treemap visualizing each depot's share of total ridership.
* Scatter chart plotting revenue against average passengers per trip, bubble-sized by ridership, to surface depots that are high-revenue but low-efficiency (or vice versa).
* Matrix with in-cell data bars summarizing all four depot-level metrics side by side.
* Depot and date slicers, both driving the responsive visuals.

### Key Insights

* Tambaram depot (TA) is the single largest depot by ridership, with 518,581 passengers over the week.
* 802 distinct routes operate across the network, unevenly spread (from 11 routes at the smallest depot to 75 at the largest).
* Revenue and passenger volume don't always move together; the scatter chart highlights depots that generate disproportionate revenue relative to their trip efficiency.

\---

# Module C — Trip-wise Performance

\[!\[Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective

Evaluate individual trips on load, revenue, and efficiency.

### Tasks Completed

* Defined a "valid ticket transaction" as a distinct ticket number per trip carrying at least one passenger, correctly excluding luggage-only and recharge-only tickets from passenger-based ratios.
* Calculated per-trip KPIs (passengers, revenue, transactions, passengers-per-transaction) across all 105,150 recorded trips, both as daily averages and as medians.
* Cross-validated trip and passenger totals against Modules A and B to confirm consistency.

### Dashboard Features

* 5 KPI cards summarizing the network's average passengers per trip, revenue per trip, transactions per trip, passengers per transaction, and total trips counted.
* Paired average-vs-median line charts for passengers-per-trip and revenue-per-trip, deliberately shown together to visualize the gap caused by merged trip records.
* Combo chart (bar + line) contrasting daily trip volume against passengers-per-transaction.
* Date slicer driving all daily-level charts.

### Key Insights

* The network averages 80.56 passengers per trip and roughly 1.19 passengers per ticket transaction.
* The gap between average and median passengers-per-trip (e.g., \~82 vs \~66 on a given day) is a visible symptom of the merged-trip data issue identified across the project.
* About 7.13 million of the \~7.34 million tickets issued were valid passenger transactions; the remainder were luggage or recharge-only tickets.

\---

# Module D — Stage-wise Passenger Movement

\[!\[Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective

Understand boarding and alighting patterns at the stage level.

### Tasks Completed

* Built boarding (D1), alighting (D2), and full origin-destination (D3) passenger flow tables from `from\_stage`/`to\_stage` and `source`/`destination` fields, cross-referenced by route direction.
* Identified and quantified a major data gap: roughly 50% of all tickets (4.24M passengers) carry no recorded destination stage.
* Constructed a ranked Top 50 origin-destination pairs table (D4), with a toggle to include or exclude unknown-destination and zero-value-ticket entries.

### Dashboard Features

* KPI cards for total boarding passengers, total alighting passengers, distinct boarding stages, and the top pair's share of network passengers.
* Top 15 boarding and destination stop bar charts, and a Top 15 origin-destination pair bar chart.
* Full Top 50 passenger movement pairs table, filterable by destination-known status.
* Direction, date, and destination-known slicers.

### Key Insights

* Half the network's ticketed passengers have no recorded alighting stage, a significant gap worth flagging to any downstream analysis relying on destination data.
* A small number of origin-destination pairs account for a disproportionate share of total movement, visible directly in the Top 50 ranking.
* Boarding and destination patterns vary meaningfully by route direction (UP vs DOWN), reflected throughout via the direction-based slicer.

\---

# Module E — Revenue \& Fare Performance

\[!\[Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective

Break down revenue by fare type, luggage charges, and payment type.

### Tasks Completed

* Broken down total ticket revenue into passenger revenue and luggage revenue, and calculated average revenue per passenger across the network.
* Classified revenue by payment type (Cash, UPI, NCMC, Card, Free), verifying that free tickets correctly contribute zero revenue share while still being counted as valid passenger trips elsewhere.
* Cross-checked revenue totals against the known 0.31% mismatch between total ticket amount and its component fields.

### Dashboard Features

* KPI cards for total ticket revenue, passenger revenue, luggage revenue, and average revenue per passenger.
* Daily line chart for total ticket revenue, and a day-by-day column chart comparing passenger versus luggage revenue.
* Donut chart showing each payment type's share of total 7-day revenue.
* Date and payment-type slicers.

### Key Insights

* Cash accounts for roughly 92% of all ticket revenue, with UPI a distant second at under 7%.
* Luggage revenue is a small fraction of total revenue, as expected, but remains consistently present day to day.
* Free-fare tickets contribute essentially 0% of revenue, confirming the revenue-based view correctly separates fare collection from ridership volume.

\---

# Module F — Temporal Passenger Demand

\[!\[Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective

Analyze how demand shifts by time of day and day of the week.

### Tasks Completed

* Calculated daily, hourly, and peak-hour passenger demand, explicitly noting that hourly figures reflect ticket issue time rather than bus departure time.
* Compared weekday (Mon–Fri) versus weekend (Sat–Sun) ridership, correctly weighting the comparison by average per day rather than raw totals, given the unequal day counts.
* Verified the week's date range (1–7 September 2025) against each day's recorded weekday to catch any mislabeling.

### Dashboard Features

* KPI cards for total network passengers and peak-hour passengers.
* Hourly passenger demand bar chart (by ticket issue time), showing the full 24-hour shape of a typical day.
* Daily passenger demand line chart across the 7-day window.
* Gauge visual showing the weekend-versus-weekday average ridership difference.
* Weekday vs weekend comparison chart.

### Key Insights

* Weekend ridership (per day) is about 4.6% higher on average than weekday ridership, a modest but consistent gap across this one-week sample.
* Ticket issuance peaks sharply around 08:00–09:00, with a pronounced overnight trough between roughly midnight and 4 AM.
* Daily ridership overall trended upward across the week, rising from \~1.18M to \~1.28M passengers per day.

\---

# Module G — Service \& Route Structure

\[!\[Python](https://img.shields.io/badge/Python-Cleaning-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)]()

### Objective

Map out the underlying route and service network.

### Tasks Completed

* Counted active routes per day and over the full week by extracting validated route identifiers from the direction field, after merging spelling/spacing variants (e.g., "64K CT" and "64KCT").
* Calculated passenger distribution by service type and by route direction (UP/DOWN), and recorded trip counts per route (with UP/DOWN combined).
* Verified the network held 802 distinct active routes and reconciled total recorded trips (\~105,131) closely against the 105,150 figure established in Module C.

### Dashboard Features

* KPI cards for total active routes and total network trips.
* Daily active-routes line chart.
* Pie chart of service-type passenger distribution.
* Top 15 bar charts for both route direction passenger share and route trip counts.
* Date and service-type slicers.

### Key Insights

* The network operates 802 distinct routes, but service-type distribution remains heavily concentrated in Ordinary buses (\~71.5% of passengers).
* The number of active routes fluctuates day to day, dipping midweek and rising again toward the end of the recorded period.
* A small number of top routes and directions account for a disproportionately large share of trips and passengers, visible in both Top 15 rankings.

\---

## Tools \& Tech Stack

\[!\[Python](https://img.shields.io/badge/Python-Pandas-blue?logo=python)]()
\[!\[Power BI](https://img.shields.io/badge/Power%20BI-Dashboards-yellow?logo=powerbi)]()
\[!\[Status](https://img.shields.io/badge/Status-In%20Progress-orange)]()

* **Python (pandas)** — ingestion, cleaning, and per-module dataset construction
* **Power BI Desktop** — one dashboard per module
* **Geospatial mapping** — route/stage visualization (in progress)

\---

## Repository Structure

```
data-of-realtime-transportation/
├── Python/                 # Cleaning \& module-building scripts
├── Cleaned Datasets/
│   ├── Module\_A/ … Module\_G/
├── Power BI/
│   ├── Module\_A/ … Module\_G/
├── Reference Data/          # bus\_stop\_coordinates.xlsx, direction\_and\_stops.xlsx
├── Maps/                    # Geospatial partner's work
└── README.md
```

\---

## Overall Project Outcome

Across 7.3 million ticket records, 33 depots, and 802 routes, the week of 1–7 September 2025 shows a network dominated by Ordinary service (\~71.5% of ridership) with steadily rising daily demand (\~1.18M to \~1.28M passengers/day), a sharp morning peak around 8–9 AM, and cash as the overwhelmingly dominant payment method (\~92% of revenue). The analysis also surfaced structural data-quality issues worth flagging to the operator — roughly 6.5% of trips appear merged in the source data, and about half of all tickets carry no recorded alighting stage — both of which were accounted for in how each module's metrics were interpreted rather than silently ignored.

\---

## Authors

**Guhamani V** — BSc IT | Data cleaning, Python pipelines, Power BI dashboards

**Keerthana M** — ME Transportation Engineering | Route \& stage map visualization

Portfolio: https://transpocode.neocities.org/
Code: https://github.com/transpocode/data-of-realtime-transportation


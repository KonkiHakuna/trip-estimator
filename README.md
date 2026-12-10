
# Trip Estimator

An end-to-end travel cost analytics tool designed to estimate, store and compare travel scenarios using external API data, user-defined expenses and interactive business intelligence reporting.

The project combines Python-based data processing, relational database design, SQL analytics and Power BI to support data-driven travel planning.

## Dashboard

![Trip Estimator Dashboard](power-bi/dashboard.png)

The interactive Power BI report provides:

- 60 travel scenarios across 10 European destinations.
- 420 individual cost records across 7 expense categories.
- 12 DAX measures for cost and time analysis.
- Interactive filters by destination, group size and trip duration.
- Destination cost comparison and expense distribution.
- Detailed scenario comparison.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Business logic and data processing |
| REST APIs | Routing, geocoding and exchange rate retrieval |
| SQLite | Relational data storage |
| SQL | Data extraction, aggregation and analytical queries |
| Pandas | Data transformation and CSV export |
| Power BI | Interactive reporting and visualization |
| Power Query | Data preparation and transformation |
| DAX | Analytical measures and KPIs |
| Git & GitHub | Version control and development workflow |

## Architecture

```mermaid
flowchart TD
    A[Routing and Geocoding API] --> D[Python Processing]
    B[NBP Exchange Rate API] --> D
    C[User Input] --> D

    D --> E[Validation and Cost Calculation]
    E --> F[(SQLite Database)]
    F --> G[SQL Analytics]
    G --> H[Pandas Data Export]

    H --> I[trips.csv]
    H --> J[costs.csv]

    I --> K[Power Query]
    J --> K

    K --> L[Power BI Data Model]
    L --> M[DAX Measures]
    M --> N[Interactive Dashboard]
```

## Key Features

### Travel Cost Estimation

The application calculates estimated travel expenses based on route distance, fuel consumption, accommodation, trip duration and group size.

Seven expense categories are supported:

- Fuel
- Accommodation
- Food
- Road fees
- Parking
- Attractions
- Other expenses

Each expense can be entered in a different currency.

### External API Integration

The application integrates external REST APIs to retrieve:

- Geographic coordinates of departure and destination locations.
- Driving distance and estimated travel duration.
- Exchange rates published by the National Bank of Poland (NBP).

All expenses are normalized to PLN for consistent analysis while preserving their original currencies and converted values.

### Travel Efficiency Analysis

Besides financial costs, the application evaluates the effective time available at the destination.

Calculated indicators include:

- Total trip cost.
- Cost per person.
- Cost per day.
- Cost per person per day.
- Total travel time.
- Effective stay time.
- Stay efficiency.
- Cost per effective stay hour.

Stay efficiency is calculated as:

```text
Stay Efficiency = Effective Stay Time / Total Trip Time * 100
```

### Relational Database

Trip scenarios are stored in a normalized SQLite database consisting of five related tables.

```mermaid
erDiagram
    LOCATIONS ||--o{ ROUTES : departure
    LOCATIONS ||--o{ ROUTES : destination
    ROUTES ||--o{ TRIPS : contains
    TRIPS ||--|{ TRIP_COSTS : includes
    TRIPS ||--|{ TRIP_EXCHANGE_RATES : uses
```

| Table | Description |
|---|---|
| locations | Geographic coordinates and country information |
| routes | Route distance and estimated travel duration |
| trips | Individual travel scenario parameters |
| trip_costs | Detailed expenses and currency conversions |
| trip_exchange_rates | Exchange rates used for each scenario |

The database uses foreign keys, indexes, constraints and transactional operations to maintain data integrity.

### SQL Analytics and Data Export

The analytical layer uses SQL joins, common table expressions (CTEs), aggregations and calculated indicators to provide:

- Trip summaries.
- Detailed expense records.
- Expense category breakdowns.
- Destination statistics.
- Scenario comparisons.

Analytical datasets are extracted using Pandas and exported to CSV files for Power BI consumption.

## Demonstration Dataset

The repository includes a ready-to-use demonstration dataset.

| Dataset | Records |
|---|---:|
| Trip scenarios | 60 |
| Cost records | 420 |
| Destinations | 10 |
| Expense categories | 7 |
| Scenario variants per destination | 6 |

The scenarios cover trips departing from Warsaw to:

| Country | Destinations |
|---|---|
| Poland | Krakow, Gdansk, Wroclaw |
| Germany | Berlin, Dresden |
| Czechia | Prague, Brno |
| Austria | Vienna |
| Slovakia | Bratislava |
| Hungary | Budapest |

The demonstration generator retrieves shared exchange rates and route information once where possible, avoiding redundant API requests for individual scenario variants.

Accommodation, food, fuel and other expense assumptions are synthetic. Routing information and exchange rates are retrieved from external APIs.

## Power BI Data Model

The report uses two analytical datasets connected through a one-to-many relationship.

```mermaid
erDiagram
    TRIPS ||--|{ COSTS : contains

    TRIPS {
        int trip_id PK
        string destination
        int people
        float days
        float total_cost_pln
        float travel_hours
        float stay_hours
        float stay_efficiency
    }

    COSTS {
        int trip_id FK
        string category
        float original_amount
        string original_currency
        float rate_pln
        float amount_pln
    }
```

The report contains 12 DAX measures:

| Measure | Description |
|---|---|
| Trip Count | Number of travel scenarios |
| Destination Count | Number of unique destinations |
| Total Estimated Cost | Combined estimated expenses in PLN |
| Average Trip Cost | Average total scenario cost |
| Average Cost per Person | Average expense per traveler |
| Average Cost per Day | Average daily trip expense |
| Average Cost per Person per Day | Average daily expense per traveler |
| Average Stay Efficiency | Average proportion of time at the destination |
| Average Travel Time | Average travel duration |
| Average Stay Time | Average effective stay duration |
| Average Cost per Stay Hour | Average expense per effective stay hour |
| Cost Category Share | Relative contribution of each expense category |

Financial measures used for cross-scenario comparisons are based on PLN-normalized values.

## Project Structure

```text
trip-estimator/
|
|-- src/
|   |-- analytics.py
|   |-- calculator.py
|   |-- database.py
|   |-- demo.py
|   |-- exchange_rates.py
|   |-- export.py
|   |-- routes.py
|   `-- trip.py
|
|-- data/
|   `-- demo/
|       |-- trips.csv
|       `-- costs.csv
|
|-- power-bi/
|   |-- Trip Estimator.pbix
|   |-- Alpine-Blue.json
|   |-- alpine-mountains.png
|   `-- dashboard.png
|
|-- main.py
|-- requirements.txt
|-- .gitignore
`-- README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/KonkiHakuna/trip-estimator.git
cd trip-estimator
```

### 2. Create a virtual environment

The following commands are intended for Windows PowerShell.

```powershell
py -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

### 3. Configure API access

Set the routing API key as an environment variable.

```powershell
$env:ORS_API_KEY = Read-Host "Enter API key"
```

The key must be valid for the routing and geocoding endpoints configured in `src/routes.py`.

The NBP exchange rate API does not require an API key.

### 4. Run the application

```powershell
python main.py
```

Enter the required trip parameters to calculate travel expenses and save the scenario to the local SQLite database.

### 5. Export analytical datasets

After saving travel scenarios, run:

```powershell
python -m src.export
```

The generated datasets will be available in:

```text
exports/trips.csv
exports/costs.csv
```

### 6. Generate demonstration data

```powershell
python -m src.demo
```

The generator creates a separate demonstration database and exports 60 travel scenarios.

```text
demo_trips.db
exports/demo/trips.csv
exports/demo/costs.csv
```

The demonstration database must not already exist before running the generator.

The repository also includes a previously generated dataset, so API access is not required to explore the existing Power BI report.

## Opening the Power BI Report

1. Install Power BI Desktop.
2. Open `power-bi/Trip Estimator.pbix`.
3. Explore the dashboard using the available filters.

To refresh the report using the included demonstration datasets:

1. Open Power Query through Transform Data.
2. Set the `DemoDataPath` parameter to the local `data/demo` directory.
3. Select Close & Apply.
4. Refresh the report.

The existing report contains imported demonstration data and can be explored without generating new scenarios.

## Current Limitations

- The current implementation supports car travel.
- Round-trip distance and duration are estimated by doubling the outbound route.
- Travel expenses are based on user input or synthetic demonstration assumptions, rather than live accommodation and fuel prices.
- Routing duration is an estimate and does not guarantee actual travel time.
- Newly generated data requires access to the configured external APIs.

## Future Development

- Power Apps interface for scenario creation.
- Additional transportation modes.
- Automated data refresh.
- Extended budget and time-value analysis.
- Improved automated testing and API error handling.

## Data Sources

- [OpenRouteService](https://openrouteservice.org/) — routing and geocoding.
- [NBP Web API](https://api.nbp.pl/) — exchange rate data.

## Author

Developed by [Konki](https://github.com/KonkiHakuna).

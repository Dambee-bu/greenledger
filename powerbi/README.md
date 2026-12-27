# GreenLedger Power BI Dashboard

## Data source

Connect Power BI Desktop to the GreenLedger PostgreSQL database.

Server: localhost:5433
Database: greenledger

Use Import mode initially.

## Tables and views

- warehouse.vw_powerbi_meter_readings
- warehouse.vw_powerbi_monthly_energy

## Recommended dashboard pages

### 1. Executive Overview
- Total energy consumption
- Total readings
- Active meters
- Average consumption per reading
- Monthly consumption trend

### 2. Regional Analysis
- Consumption by region
- Regional monthly trends
- Regional comparison
- Reading volume by region

### 3. Meter Performance
- Highest-consuming meters
- Consumption distribution
- Meter-level historical trends

## Suggested visuals

- KPI cards
- Line chart for monthly consumption
- Bar chart for regional consumption
- Matrix for region and month
- Table for highest-consuming meters
- Date and region slicers

## Suggested DAX measures

Total Consumption (kWh) =
SUM(vw_powerbi_meter_readings[consumption_kwh])

Total Readings =
COUNTROWS(vw_powerbi_meter_readings)

Active Meters =
DISTINCTCOUNT(vw_powerbi_meter_readings[meter_id])

Average Consumption =
AVERAGE(vw_powerbi_meter_readings[consumption_kwh])

Monthly Consumption =
CALCULATE(
    [Total Consumption (kWh)],
    ALLEXCEPT(
        vw_powerbi_meter_readings,
        vw_powerbi_meter_readings[year],
        vw_powerbi_meter_readings[month]
    )
)

Previous Month Consumption =
CALCULATE(
    [Total Consumption (kWh)],
    DATEADD('Date'[calendar_date], -1, MONTH)
)

## Important

Create a proper Date table in Power BI and relate it to
vw_powerbi_meter_readings[calendar_date].

The PostgreSQL views must be deployed after the warehouse
schema and dimension/fact data have been populated.

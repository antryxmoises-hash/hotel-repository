# Hotel Operations & Guest Spending Dashboard

Interactive executive dashboard built with **Python, Streamlit, pandas and Plotly** for a hotel case study (Hotel International Minitos).

## Business questions answered
- What percentage of reservations showed up, and what is the no-show rate?
- What is the average guest arrival time?
- What percentage of guests check in late?
- Which category generates the most revenue, and which is used the most?
- Which payment method is the most popular?
- Which category has the highest average ticket?
- Is there a relationship between nights stayed and total guest spending?

## Data preparation
- Merged three Excel datasets: check-ins, clients and consumption.
- Calculated stay length (nights) and arrival time.
- Removed consumption records linked to no-show reservations to keep the data consistent.
- Aggregated total spending per guest.

## Tech stack
Python | pandas | Streamlit | Plotly | Excel

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `app.py`: dashboard code
- `CheckInHotel.xlsx`, `Clientes.xlsx`, `ConsumoHotel.xlsx`: datasets (academic case)

## Author
Adrian Moises | Data Analyst

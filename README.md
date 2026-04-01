\# Onelab AI Fitness Assessment – Payment Reconciliation



\## Problem



A payment platform records customer transactions instantly, while the bank settles funds 1–2 days later. At month end, all transactions should have matching settlements, but mismatches can occur.



\## Solution



This project generates synthetic payment and settlement data, intentionally plants edge cases, and runs reconciliation logic to identify mismatches.



\## Edge Cases Included



\* Transaction settled in the following month

\* Rounding difference

\* Duplicate entry

\* Refund without matching original transaction



\## Tech Stack



\* Python

\* Pandas

\* Streamlit



\## How to Run



```bash

py -m pip install -r requirements.txt

py -m streamlit run app.py

```



\## Output



The app shows:



\* Platform transactions

\* Bank settlements

\* Reconciliation summary

\* Mismatch report




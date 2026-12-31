# ClaimCheck

A small Python and SQLite dashboard for reviewing fictional pharmacy payments. Which claims have higher patient payments than plan payments? The answer is 3 of 8 in the sample. This is a review queue. A flag alone cannot establish a billing error.

## Run locally

Use Python 3.9 or newer with SQLite. No packages, API keys or internet connection are needed. Keep the data fictional. The local demo has no authentication or secure storage.

1. Unzip the folder and open it in VS Code. Choose Terminal → New Terminal.
2. Run `python3 -m unittest -v` to run the seven tests.
3. Run `python3 app.py` and open http://127.0.0.1:8765 in a browser.
4. Press Control+C in the terminal to stop the server. On Windows use `py` in place of `python3`.

For a quick offline tour, double-click **ClaimCheck.html**. It uses saved results. Run `python3 preview.py` after changing Python or SQL to regenerate the snapshot. The live version uses **index.html** through the server.

## How it works

1. **sample.sql** defines eight fictional claims and two plans. For this exercise, each bill has exactly two payers and no adjustments. All values are integer cents to preserve one-cent differences.
2. **app.py** builds a small in-memory SQLite database per request. A parameterized SELECT joins claims with plans. Rebuilding avoids leftover demo state but would be inefficient at scale.
3. **review()** subtracts the plan payment (insurer) from the patient payment. A result above zero triggers review. **report()** totals the selected plan before the table filter runs.
4. **index.html** fetches JSON from **GET /api/claims**. Try **/api/claims?plan=A** for Aspen or **?plan=B** for Birch. Unknown plans return HTTP 400. The dashboard formats cents as dollars.
5. **test_app.py** checks both sides of the comparison, ties, sample totals, balanced payments, plan filtering and invalid requests.

| Claim | Patient | Plan | Difference | Result |
| --- | ---: | ---: | ---: | --- |
| RX-103 | $30.00 | $15.00 | $15.00 | Review |
| RX-104 | $33.60 | $33.60 | $0.00 | Pass |
| RX-107 | $49.38 | $49.37 | $0.01 | Review |
| RX-108 | $56.25 | $20.00 | $36.25 | Review |

The sample has $729.20 in billed amounts and $250.23 in patient payments. The table’s Needs review filter leaves those totals unchanged.

## Development note

The portfolio owner chose the review rule. AI generated the initial implementation and tests. This demonstration uses no real claims, clinical recommendations or automated coverage decisions.

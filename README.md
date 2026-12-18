# Sales Report Check

Should an empty order list become a $0 sales report? Only when the source confirms the sync finished for the requested business day and an independent order count agrees.

This Python command checks a local JSON export before it reaches a dashboard or an AI summary. It makes no network calls. The three examples use fictional orders.

## Run it

Use Python 3.10 or later. No dependencies or credentials are needed.

```sh
python report_check.py complete.json --day 2026-12-18
python report_check.py zero.json --day 2026-12-18
python report_check.py partial.json --day 2026-12-18
python -m unittest -v
```

| Example | Expected result | Exit |
|---|---|---|
| complete | Two orders, $35.49 | 0 |
| zero | Confirmed empty day, $0.00 | 0 |
| partial | One of two orders missing, no total | 1 |

## Connect a workflow

1. Fetch every page for one business day using the shop's time zone. Set `status` to `complete` only after every page succeeds. Record the source's independent `expected_count`. Counting the downloaded rows a second time defeats this check.
2. Write the JSON using the example schema. Supply the intended date separately via `--day`. Use unique string IDs and integer USD cents.
3. Parse stdout as JSON. Forward a total only on exit 0 and `status=ready`. On any other result, alert a human and stop the summary. Missing input and validation errors never produce a total.

## Limits

This example checks the supplied metadata. It cannot detect a source that incorrectly marks an incomplete export complete with a matching count. It assumes gross USD sales and excludes refunds, currency conversion and live API authentication. Keep real order data out of version control.

Project by [Piyush Nath](https://www.linkedin.com/in/piyushnath11/) with AI-assisted development.

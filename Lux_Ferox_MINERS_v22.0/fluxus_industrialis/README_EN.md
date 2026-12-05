# FLUXUS INDUSTRIALIS — lot 160 / v17.0

Fixed offline civil insulation panel benchmark over eight weeks. Three inherited delivery scenarios × four prescribed equipment calendars × three recovery modes = 36 configurations. First four weeks use the delivery scenario; last four are nominal. Production in blocks of 20 preserves the lot 158 series inspection offsets. Initial virgin stock 250 kg, weekly demand 80, blank mass 5 kg, finished panel mass 4 kg. No actual purchasing.

The state tracks virgin and secondary inventories, recovery candidates, quarantine, residues, finished goods and unmet demand. Sales leave the mass boundary; exact weekly mass closure. Electricity is an input ledger, not thermodynamic energy closure: 2 kWh/start + 10 kWh/week + recovery. All costs are hypothetical: 24 EUR/sale, 8 and 9 EUR/blank, non-energy conversion 3 EUR/start, fixed overhead 250 EUR/week, service 100 EUR/event, electricity 0.20 EUR/kWh. Simplified cash receipts and spending exclude the already acquired initial inventory, inventory valuation, depreciation, taxes, financing and unspecified costs. Receipts fixed, no autonomous acquisition or optimization.

Run `python -m unittest discover -s tests -p test_organum162_campaign.py -v`. JSON contains 288 weekly records. Aggregate crosschecks are in `examples/lot162/CROSSCHECK.json`. No physical validation.

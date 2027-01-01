# Independent review capacity

Interactive companion and public reproduction subset for **Staffing independent review of university grade appeals under conflicts of interest**, discussion version R07.

## Use
Open `index.html` alongside `solver.js` in a browser, or visit the GitHub Pages deployment when enabled. No network request is used by the calculator; no case records or identifiers should be entered. All presets are hypothetical and no institutional outcome is asserted.

```sh
python test_calculator.py
python evaluate.py example.json
node test_browser.js
python build_browser_cases.py
node test_browser.js
```

Python 3.10+ and Node.js use their standard libraries. The browser parity suite contains 282 cases, comparing the exact threshold or conservative lower bound and decision with the independent Python implementation. The Python reference replays finite obstructions via expanded flow. The browser has a 500,000-candidate safety limit. It reports a conservative result when a reviewer-side cap binds outside the reduction.

- `composition.csv`, `concentration.csv`: derived hypothetical scenario results.
- `verification.json`: numerical validation summary inherited from R06; the full original evidence package is retained separately.
- `comparison.csv`: mathematical literature comparison.
- `browser_cases.json`: parity test fixtures.
- `solver.js` and `index.html`: browser implementation.

This public subset does not include individual directory rows, private material, the discussion manuscript or proposed author attributions. The complete technical supplement and its reproducibility archive accompany the manuscript separately. A finite threshold marks a possible obstruction, not an observed shortage. No affiliation or endorsement is implied. Source is publicly readable; no third-party redistribution license is asserted.

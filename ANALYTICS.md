# Website analytics

The GitHub Pages site uses Umami Cloud Hobby for optional, cookie-free measurement. On a first visit, the analytics script loads only after someone selects **Allow analytics**. The site remembers either choice in this browser for up to 180 days. After an opt-in, measurement starts automatically on later visits in that browser while the choice is valid. The saved choice contains only the answer and its expiration. When browser storage is unavailable, a choice can still apply to the current tab. Earlier tab-only choices stay tab-only.

**Keep analytics off** and **Turn analytics off** leave the puzzle, results and GitHub links usable. Turning it off saves a refusal and stops new tracking in open site tabs. An expired choice leaves collection off until a visitor opts in again. Global Privacy Control and Do Not Track also keep analytics off.

The public site uses the same consent controls everywhere. Cookie-free collection alone does not establish that a particular analytics setup qualifies for a consent exemption. [CNIL audience-measurement guidance](https://www.cnil.fr/fr/cookies-solutions-pour-les-outils-de-mesure-daudience) · [EDPB ePrivacy guidance](https://www.edpb.europa.eu/documents/guideline/guidelines-22023-on-technical-scope-of-art-53-of-eprivacy-directive_en)

The site sends the page path, approved campaign labels and event name. A custom event carries the experiment ID. It sends no user IDs, answer choices, log lines, referrers or arbitrary query parameters. Umami uses a rotating salted hash of IP address and browser User-Agent to estimate visitors. An estimate can merge visitors on shared connections or split visitors across devices, network changes or salt rotations. Session recordings are disabled. The Python experiments run independently of this website. [Umami metric definitions](https://docs.umami.is/docs/metric-definitions)

## What counts

| Measure | When it counts |
| --- | --- |
| Page view | Once per page path per tab after opt-in. The root and `index.html` count as the same path. |
| `experiment_started` | The first actual round-one answer in an opted-in tab. |
| `experiment_completed` | The same puzzle attempt reaches an actual round-two answer. Incorrect answers still count as participation. |
| `source_code_clicked` | An actual click on the clean link to the GitHub experiment. This measures the click, separately from the destination loading. |
| `results_viewed` | The first view of a results page for that experiment after opt-in. |

Each custom event is sent at most once per experiment per opted-in tab. The puzzle reset, repeated clicks and refreshes reuse the same counters. Activity before opt-in stays out of the results. Turning analytics off clears the tab's campaign and event state. A new tab, closed tab, or a deliberate new opt-in can begin a new count. Browser blockers, failed requests and people who leave analytics off reduce the measured audience.

## Campaigns

- [Experiment 001 · LinkedIn](https://send2mridul.github.io/beyond-the-benchmark/?utm_source=linkedin&utm_medium=social&utm_campaign=experiment-001)
- [Experiment 001 · Medium](https://send2mridul.github.io/beyond-the-benchmark/?utm_source=medium&utm_medium=article&utm_campaign=experiment-001)

The site carries these labels between its own experiment pages. In an opted-in tab, the most recent valid tagged entry for that experiment takes precedence. The GitHub link stays clean. A measured visit with the LinkedIn label is an arrival through a tagged URL, including a possible reshare. LinkedIn's outbound click count comes from LinkedIn's own post analytics.

## Reuse and check

Pages share `docs/analytics.js` and `docs/analytics.css`. Put a stable `data-experiment` on each page's body, add `data-results` for a results page, mark campaign-preserving internal links with `data-analytics-nav` and mark the GitHub link with `data-source-code`. Use a matching `utm_campaign=experiment-<id>` for each new experiment. The puzzle dispatches `btb:puzzle-answer` with the actual round number and `btb:puzzle-reset` when starting over. Keep result page generator output in sync with its HTML.

Use a browser interception test for changes to the collector payload. It should exercise consent denied, consent accepted, revocation, both puzzle rounds and repeat visits without forwarding those requests. Any explicit test sent to Umami should use the `btb-qa` tag. Filter reports to **Tag is `btb-live`** before reading genuine traffic. Use a single date range and Umami's **Visitors** metric for estimated distinct participants, filtered to the one event and campaign of interest. Keep total event counts separate. [Umami filters](https://docs.umami.is/docs/filters) · [Breakdown report](https://docs.umami.is/docs/breakdown)

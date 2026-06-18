# Changelog

All notable changes are documented here, following
[Keep a Changelog](https://keepachangelog.com/) and [SemVer](https://semver.org/).

## [0.2.0]

### Added
- **Breach-time prediction**: `add_business_minutes()` (the inverse of
  `business_minutes_between`, property-tested) walks business hours forward to
  the exact wall-clock breach time. `Assessment` gains `breach_at` + `to_dict()`,
  and the HTML dashboard a "Breaches" column.
- `load_tickets()` to parse tickets from JSON, and a `slawatch` CLI
  (human / `--json` / `--html`; exit 1 if any ticket has breached).

## [0.1.0]

### Added
- True business-hours SLA risk scoring: `business_minutes_between`, `risk_score`,
  `assess`, `rank`, the `BusinessHours`/`Ticket` models, and an HTML dashboard.

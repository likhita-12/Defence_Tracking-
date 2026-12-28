# Integrated AI-Based Defense Personnel Tracking and Smart Incident Response System

A web-based decision-support dashboard that monitors **simulated** defense personnel on a live map, with a design for anomaly detection, risk scoring and tamper-evident mission logging.

> **Note:** This is an academic prototype. All personnel, positions and health values are simulated. It is not intended for operational use.

![Monitoring dashboard showing simulated personnel, zones and a personnel card](docs/dashboard.png)

## Features and status

| Feature | Status |
|---|---|
| Live map with simulated personnel markers and movement trails | Working |
| Patrol and restricted zones shown on the map | Working (display) |
| Per-person status, risk score and health indicators | Working (display) |
| Automatic geo-fence alerts and anomaly detection | In progress |
| Heatmap, safer routes and response suggestions | In progress |
| Authentication, digital identity and hash-chained ledger | In progress |

## Architecture

| Layer | Contents |
|---|---|
| Data | Personnel simulator, zone definitions, event store |
| Processing | Geo-fencing, anomaly detection, risk prediction, incident response |
| Security | Blockchain-based identity and secure log |
| Presentation | Web dashboard: map, trails, zones, risk, alerts |

## Tech stack

- **Front end:** HTML5, CSS3, JavaScript
- **Maps:** Leaflet, MapTiler tiles, OpenStreetMap data
- **Analytics:** Python 3; distance and density rules, DBSCAN, Isolation Forest
- **Routing:** risk-weighted shortest path
- **Security:** SHA-256 hash-chained ledger, digital signatures

## Getting started

### Requirements

- A current version of Chrome, Firefox or Edge
- A [MapTiler](https://www.maptiler.com/) API key
- An internet connection for map tiles

### Run the dashboard

1. Clone the repository.
   ```bash
   git clone https://github.com/<username>/<repository>.git
   cd <repository>
   ```
2. Add your MapTiler key to the project configuration. Restrict the key to your own origin and do not commit it.
3. Open the dashboard in your browser.
4. Check that the simulated-data banner is visible, then use the **TRAILS**, **ZONES** and **Risk** buttons to switch layers.

## Using the dashboard

- **Green** markers are Safe, **amber** are Warning and **red** are Critical.
- Dashed lines show recent movement.
- Patrol zones are drawn in amber and restricted zones in red.
- Select a marker to see rank, name, call sign, unit, risk score, speed, fatigue, stress, last-seen time and coordinates.

## Limitations

- Data is simulated, so field accuracy is not established.
- Thresholds and risk weights are design parameters that need validation.
- A hash chain alone does not detect removal of the latest blocks or a full rewrite of later blocks. The latest hash should also be stored externally.

## Roadmap

- Complete and integrate the alert, anomaly, heatmap, identity and ledger modules
- Connect real GPS and wearable-sensor feeds
- Learn risk weights and thresholds from data
- Add offline operation, mobile clients and multi-commander roles

## Research paper

*Integrated AI-Based Defense Personnel Tracking and Smart Incident Response: Architecture, Algorithms and Simulation-Based Evaluation.* Accepted for publication in the International Journal of Scientific Development and Research (IJSDR), paper ID IJSDR_313509.

## Team

- Likhita Gattamaneni
- Harifa K A
- Harsh Singh
- Mousami M

**Guide:** Mr. Beerappa B, Assistant Professor, Department of CSE, BMS Institute of Technology and Management, Bengaluru

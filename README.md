# Integrated AI-Based Defense Personnel Tracking and Smart Incident Response System

A web-based dashboard that monitors **simulated** defense personnel on a live map, showing their movement, zones, status and risk score.

![Monitoring dashboard showing simulated personnel, zones and a personnel card](docs/dashboard.png)

## Features

- Live map with simulated personnel markers and movement trails
- Patrol and restricted zones drawn on the map
- Status, risk score and health indicators for each person
- Colour legend and single-click personnel card
- Layer toggles for trails, zones and risk

## Tech stack

- **Front end:** HTML5, CSS3, JavaScript
- **Maps:** Leaflet, MapTiler tiles, OpenStreetMap data

## System architecture

The layered design of the system. The prototype implements the dashboard and simulation parts described under Features; the full analytics and security layers are the design target.

```mermaid
flowchart TB
    subgraph D[Data layer]
        S[Personnel simulator]
        Z[Zone definitions]
        E[(Event store)]
    end
    subgraph P[Processing layer]
        G[Geo-fencing engine]
        A[Anomaly detection]
        R[Risk prediction]
        I[Incident response]
    end
    subgraph X[Security layer]
        L[Blockchain identity and secure log]
    end
    subgraph V[Presentation layer]
        W[Web dashboard]
    end
    D --> P --> X --> V
```

## Algorithm design

### Monitoring cycle

```mermaid
flowchart LR
    A[Position and health sample] --> B[Geo-fence check] --> C[Anomaly detection] --> D[Risk scoring] --> E[Alert and suggestion] --> F[Ledger and dashboard]
```

### Risk model

Each person's risk score combines five normalised inputs:

$$R = 100\,(0.30Z + 0.20F + 0.20S + 0.15M + 0.15I)$$

| Symbol | Input | Weight |
|---|---|---|
| Z | Zone risk | 0.30 |
| F | Fatigue | 0.20 |
| S | Stress | 0.20 |
| M | Motion anomaly | 0.15 |
| I | Isolation | 0.15 |

| Score | Band |
|---|---|
| Below 40 | Safe |
| 40 to below 70 | Warning |
| 70 and above | Critical |

The weights and thresholds are configurable and have not been validated on field data.

### Core techniques

| Problem | Technique in the design |
|---|---|
| Is a person inside a zone? | Ray casting for polygons, distance test for circles |
| Is a person separated from the team? | Haversine nearest-teammate distance |
| Is movement unusual? | Inactivity timer and z-score on speed |
| Which route is safer? | Risk-weighted shortest path |
| Has a log been altered? | SHA-256 hash chain verification |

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

- All data is simulated, so field accuracy is not established.

## Research paper

*Integrated AI-Based Defense Personnel Tracking and Smart Incident Response: Architecture, Algorithms and Simulation-Based Evaluation.* Accepted for publication in the International Journal of Scientific Development and Research (IJSDR), paper ID IJSDR_313509.

## Team

- Likhita Gattamaneni
- Harifa K A
- Harsh Singh
- Mousami M

**Guide:** Mr. Beerappa B, Assistant Professor, Department of CSE, BMS Institute of Technology and Management, Bengaluru

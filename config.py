"""Starting thresholds and weights.

These are initial settings for the decision-support demo. They are not
validated operational limits.
"""

ISOLATION_METRES = 100
ISOLATION_SECONDS = 5
INACTIVITY_KMH = 0.5
INACTIVITY_SECONDS = 120
Z_THRESHOLD = 3.0
Z_HISTORY_SECONDS = 120
Z_MIN_HISTORY = 5

# R = 30*zone + 20*fatigue + 20*stress + 15*motion + 15*isolation
# which is 100 * (0.30, 0.20, 0.20, 0.15, 0.15). Inputs are 0–1.
WEIGHT_ZONE = 30
WEIGHT_FATIGUE = 20
WEIGHT_STRESS = 20
WEIGHT_MOTION = 15
WEIGHT_ISOLATION = 15

ZONE_VALUES = {
    "safe": 0.1,
    "patrol": 0.5,
    "restricted": 1.0,
    "unclassified": 0.3,
}

RISK_WARNING = 40
RISK_CRITICAL = 70

ROUTE_LAMBDA = 2.0
ROUTE_GRID_N = 36
MAP_BOUNDS = (13.01, 77.54, 13.07, 77.62)  # south, west, north, east
HEBBAL = (13.04, 77.58)
MAP_ZOOM = 15

REPLAY_TICK_SECONDS = 0.1

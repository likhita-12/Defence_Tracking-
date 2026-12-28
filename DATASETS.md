# Data sources

Status of this checkout:

- GeoLife zip is present at `data/raw/geolife/Geolife_Trajectories_1.3.zip` (file date 2026-12-28). `User Guide-1.3.pdf` inside that zip was read before the parser was written. `prepare_data.py` writes `data/processed/replay.json`.
- WESAD file `data/raw/wesad/WESAD.zip` (file date 2026-12-28) is truncated: Python reports `BadZipFile`. It was not read. Stress is empty.
- FatigueSet is not in `data/raw/fatigueset`. Fatigue is empty.

Raw files belong in `data/raw/` and are listed in `.gitignore`. Do not commit or redistribute them. The GeoLife licence also forbids redistributing the data or derivative works. Keys belong in `.env` (see `.env.example`), never in git.

Download date recorded from the local file dates above, not from a vendor receipt.
Files used: the GeoLife zip, its user guide, `labels.txt` for the selected users, and the `.plt` files named in `replay.json`.
Transformations applied: see the GeoLife section below. No stress or fatigue values were created.

## Where to put each download

Unzip or copy so these folders exist and are non-empty:

- `data/raw/geolife/`
- `data/raw/wesad/`
- `data/raw/fatigueset/`

Then say that the files are in place. The next step is to open each dataset's own readme, record the real columns in this file, and only then write a parser.

## Microsoft GeoLife GPS Trajectories 1.3

- Role: movement. 182 users, civilian GPS trips. A later step will replay selected walking segments as a fictional team. That replay is not a real unit.
- Page: https://www.microsoft.com/en-us/download/details.aspx?id=52367
- File: `Geolife Trajectories 1.3.zip` (about 299 MB). After the licence is accepted, Microsoft serves it from `https://download.microsoft.com/download/F/4/8/F4894AA5-FDBC-481E-9285-D5F8C4C4F039/Geolife%20Trajectories%201.3.zip`.
- Licence: Microsoft Research License, non-commercial. Open the download page, read the licence, and accept it yourself before using the file. This project does not accept the licence on your behalf.
- Citation: Yu Zheng, Hao Fu, Xing Xie, Wei-Ying Ma, and Quannan Li. GeoLife GPS trajectory dataset. Microsoft Research.
- User guide opened from the zip (`User Guide-1.3.pdf`, sections 4.1 and 4.2). Lines 1–6 of each `.plt` are ignored. Each later line is latitude, longitude, a field that is 0, altitude in feet, a day count since 1899-12-30, a date string, and a time string. Date and time are GMT. `labels.txt` is a header plus tab-separated start, end, and mode. Modes include `walk`.
- Transformation applied in `backend/data/geolife.py`: keep rows whose mode is `walk` and whose duration is 180–720 seconds; read the `.plt` points inside that window; resample to 1 Hz by linear interpolation of latitude and longitude; keep a segment only when it has at least 60 samples, a median speed of 1.5–7.5 km/h, and a net displacement of at least 120 m; take at most one segment from each GeoLife user, up to 8 users; cut every track to the shortest length. Align the clocks by starting each track at replay time 0. Shift each track so its first point lands on Hebbal (13.04 N, 77.58 E) plus a fixed north/east offset of a few tens of metres. Longitude is scaled by cos(13.04°). The names on the cards are fictional and are not the GeoLife users.

## WESAD (15 subjects)

- Role: stress. Condition labels, not a 0–100 score. A later step will train a classifier with a subject-wise split and use stress probability × 100.
- Catalogue: https://archive.ics.uci.edu/dataset/465/wesad
- Download page: https://ubi29.informatik.uni-siegen.de/usi/data_wesad.html
- File: ICMI'18 dataset, about 2.5 GB zipped, linked from that page: https://uni-siegen.sciebo.de/s/HGdUkoNlW1Ub0Gx
- Licence: academic, non-commercial. Cite the authors. The Siegen page requires the citation below; use the data only on those terms.
- Citation: Philip Schmidt, Attila Reiss, Robert Duerichen, Claus Marberger, and Kristof Van Laerhoven. 2018. Introducing WESAD, a Multimodal Dataset for Wearable Stress and Affect Detection. In *Proceedings of the 20th ACM International Conference on Multimodal Interaction (ICMI '18)*. https://doi.org/10.1145/3242969.3242985
- UCI citation: Philip Schmidt and Attila Reiss. 2018. WESAD (Wearable Stress and Affect Detection). UCI Machine Learning Repository. https://doi.org/10.24432/C57K5T
- Readme inside the zip: not opened from this checkout yet, so no parser exists. The public description says each subject folder contains `SX.pkl`, `SX_quest.csv`, device exports, and `SX_readme.txt`. Those names will be confirmed from the local files before any column is used.
- Planned transformation, not yet applied: subject-wise train/test split (no person in both), classifier stress probability × 100.

## FatigueSet (12 participants in the brief; the dataset page describes 12 participants × 3 sessions)

- Role: fatigue. A later step will derive a 0–100 value from self-reported fatigue ratings. The formula will be written here only after the survey columns are read from the files.
- Page: https://www.esense.io/datasets/fatigueset
- Download: the Download button on that page opens https://drive.google.com/file/d/1i-LPuF6j91T77tAjmZ7TqZfYYPBlTE5_/view?usp=sharing
- Terms: read the dataset page before use. The page requires this citation and states © Nokia Bell Labs 2021. The "Terms of Use" link in the page footer is an empty `#` anchor, so it does not open a separate terms document. Follow the terms shown on the dataset page and on the Drive download itself.
- Citation: Manasa Kalanadhabhatta, Chulhong Min, Alessandro Montanari, and Fahim Kawsar. 2021. FatigueSet: A Multi-modal Dataset for Modeling Mental Fatigue and Fatigability. In *15th International Conference on Pervasive Computing Technologies for Healthcare (PervasiveHealth)*.
- Layout published on the page, not yet confirmed from a local readme: `[participant_id]/[session_id]/` plus `README.md`, `metadata.csv`, `pre_task_survey.xslx`, and `preliminary_questionnaire.xslx` in the main folder. Sensor-file columns are described only in that README, which is not on disk here.
- Planned transformation, not yet applied: map the self-reported fatigue rating onto 0–100 and document the formula.

## Base map

- OpenStreetMap, https://www.openstreetmap.org , ODbL. The map will show Leaflet, MapTiler, and OpenStreetMap contributor attribution. Map tiles are requested from MapTiler with the key in `.env`. No map data is stored under `data/raw/`.

## Pairing

GPS, stress, and fatigue come from different people. Any later pairing is for demonstration only and must be labelled as such in the interface. The permanent banner text is `REPLAYED PUBLIC DATA · DEMO` (hover: `Public research data. Not real defense personnel.`).

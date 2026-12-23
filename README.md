# WHERE IS MY MOON?

A Moon position finder.

**WHERE IS MY MOON?** is my first large-scale personal project in Python. After working with Python for a few months, I wanted to build an end project that actually meant something to me. Ideas like 2D heat transfer analysis or pipe flow analysis felt too artificial. As an astrophile who loves watching the Moon and stars, I started this after a night of struggling to spot the Moon in the sky—so I decided to build a tool that tells me where it is at a given time.

After looking into Skyfield, the Meeus lunar algorithm, altitude, and azimuth, the core idea turned out to be straightforward: pass in your location coordinates, date, and time, and get back two angles:
- **Azimuth:** Compass bearing in degrees from 0° North (how far to turn).
- **Altitude:** Elevation angle from 0° (horizon) to 90° (directly overhead).

Instead of relying on an existing astronomy library like Skyfield, I implemented the math from Jean Meeus's *Astronomical Algorithms*—covering both the lunar algorithm and coordinate transformations. Doing the math from first principles simply felt cooler than wrapping a library.

## Project Structure

The codebase consists of four core modules plus a main script that ties them together (along with a validation script):

1. **`time_utils`:** Validates the input date and time and computes the required time quantities—including JDE (Julian Ephemeris Century), GMST (Greenwich Mean Sidereal Time), LST (Local Sidereal Time), and dynamical time `T`. Returns `T` and `GMST`.
2. **`Moon_algorithm`:** The core math module. Implements the Meeus lunar algorithm, takes dynamical time `T`, and returns geocentric ecliptic longitude, geocentric ecliptic latitude, and Earth–Moon center-to-center distance.
   - *Mental model:* Imagine sitting at Earth's center looking at the Moon. Geocentric latitude is how far you tilt from the ecliptic plane toward the poles; geocentric longitude is how far you turn eastward from the vernal equinox (where the celestial equator meets the ecliptic plane, the Sun's apparent path).

![Geocentric ecliptic coordinates of the Moon: longitude, latitude, and Earth–Moon distance](geo_lat_long.png)

3. **Coordinate transformation module:** Converts geocentric coordinates to topocentric coordinates and applies parallax corrections. Takes `T`, `GMST`, geocentric longitude and latitude, and observer coordinates; returns azimuth and altitude.

![Horizontal coordinates of the Moon: altitude and azimuth](azi_alt.png)

4. **Visualization:** Generates up to three plots from the computed angles and ephemeris data:
   - A polar plot of current azimuth
   - A square plot of current altitude
   - A rectangular plot of the Moon's daily path (altitude vs. time in hours)
   - *Conditional visibility:* If altitude is negative (Moon below the horizon), the first two plots are omitted with a message and only the daily path is shown.

![Moon above the horizon: full three-panel view](display_moon.png)

![Moon below the horizon: only the daily path is shown](display_no_moon.png)

5. **Validation:** Benchmarks the calculation pipeline against Skyfield. The validation script checks two things: sidereal time from `time_utils` and the final altitude and azimuth from `MOON_MAP`, each compared against Skyfield (JPL DE440s) for eight test cases. Tolerances are 0.01° for sidereal time and 0.02° for altitude and azimuth.

6. **Main_pipeline:** Glues the modules together into the execution pipeline.

> **AI-assisted parts:** I wrote the core math modules myself, while Claude generated the initial drafts for the visualization and validation files—which still took a few hours of review and debugging to integrate cleanly.

## Input Format

- **Time (24-hour string):** `"HH.MM.SS"`
- **Date (string):** `"DD/MM/YYYY"`
- **Location:** Latitude and longitude in decimal degrees

## Limitations

- **IST-only offset:** Time-zone handling is currently hardcoded to IST, so it cannot be used directly for arbitrary time zones yet.

## Validation

The validation script (`full.py`) compares the project against Skyfield at eight test cases. Each row shows the program's result, Skyfield's result, and the difference.

**Step 1: time_utils (sidereal time, GMST in degrees)**

| Date | Time | GMST ours | GMST Skyfield | Difference | Result |
|---|---|---|---|---|---|
| 21/12/2026 | 09.34.00 | 150.7470 | 150.7474 | −0.0003 | PASS |
| 14/12/2026 | 18.55.00 | 284.4815 | 284.4819 | −0.0004 | PASS |
| 14/12/2026 | 09.20.00 | 140.3379 | 140.3383 | −0.0004 | PASS |
| 14/12/2026 | 02.00.00 | 30.0368 | 30.0371 | −0.0004 | PASS |
| 21/12/2026 | 12.00.00 | 187.3470 | 187.3473 | −0.0003 | PASS |
| 21/12/2026 | 18.00.00 | 277.5934 | 277.5937 | −0.0003 | PASS |
| 21/12/2026 | 21.00.00 | 322.7166 | 322.7169 | −0.0003 | PASS |
| 01/01/2000 | 17.30.00 | 280.4606 | 280.4621 | −0.0015 | PASS |

8/8 within 0.01°.

**Step 2: MOON_MAP (altitude and azimuth, degrees)**

| Date and time | Lat, Lon | Altitude: ours / Skyfield | Δ alt | Azimuth: ours / Skyfield | Δ az | Result |
|---------------|------------|--------------------------|-----------|--------------------------|-----------|---------|
| 21/12/2026 09.34.00 | 8.93, 76.68 | −59.1799 / −59.1778 | −0.0021 | 4.7526 / 4.7558 | −0.0032 | PASS |
| 14/12/2026 18.55.00 | 8.52, 76.94 | 46.5657 / 46.5641 | +0.0016 | 238.5058 / 238.5052 | +0.0006 | PASS |
| 14/12/2026 09.20.00 | 0.00, 0.00 | −74.3091 / −74.3078 | −0.0012 | 179.5302 / 179.5256 | +0.0046 | PASS |
| 14/12/2026 02.00.00 | 8.52, 76.94 | −60.2337 / −60.2346 | +0.0009 | 250.0592 / 250.0560 | +0.0031 | PASS |
| 21/12/2026 12.00.00 | 28.61, 77.21 | −27.6867 / −27.6841 | −0.0026 | 39.8060 / 39.8063 | −0.0003 | PASS |
| 21/12/2026 18.00.00 | −33.87, 151.21 | 28.8912 / 28.8886 | +0.0025 | 340.2330 / 340.2320 | +0.0011 | PASS |
| 21/12/2026 21.00.00 | 51.51, −0.13 | 18.0282 / 18.0309 | −0.0027 | 74.8065 / 74.8063 | +0.0001 | PASS |
| 01/01/2000 17.30.00 | 8.52, 76.94 | −46.1934 / −46.1948 | +0.0014 | 263.0872 / 263.0898 | −0.0026 | PASS |

8/8 within 0.02°. The largest altitude difference is 0.0027° and the largest azimuth difference is 0.0046°.

## Roadmap (v1 → Next)

- Moonrise/moonset times and lunar phases
- Atmospheric refraction corrections for higher horizon accuracy
- Better visualizations and UI
- Generalized time-zone offset support for global locations
- Planetary positions for Mars, Jupiter, and Saturn (using *Astronomical Algorithms*)

## Thought

This has nothing technical.
During the idea and building process, I thought, why should I make something like this? It just tells some angle directions based on the location, date, and time—even you felt that, right?
This can be useful for people who are interested in skywatching. Setting up a telescope to see a lunar event needs a precise location, and this works well for that.
Anyone could build something like this with AI within minutes. I finished the first file, `time_utils`, in September, and after a long time of no coding, I started after the exams and finished the 0th version within 2 weeks, and this is the 1st version. The 0th version didn't have the visualization part; it just printed the numbers.
The visualization and validation files were entirely made by Claude. It just took a few minutes, and after a few hours of correction and debugging, the files were ready for the pipeline.
I strongly believe that programming isn't about typing speed. It's about diving to the core of a problem and building the simplest, most direct logic that solves it in the fewest steps.
That's it.

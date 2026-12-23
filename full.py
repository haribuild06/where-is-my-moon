from datetime import datetime, timedelta

from skyfield.api import load, wgs84

from main_pipeline import MOON_MAP
from time_utils import time_date

UTC_OFFSET_HOURS = 5.5       # must match the offset in time_utils
TOL_DEG = 0.02               # altitude and azimuth tolerance
TOL_GMST_DEG = 0.01          # sidereal time tolerance

TEST_INPUTS = [
    ("21/12/2026", "09.34.00", 8.931694, 76.675333),
    ("14/12/2026", "18.55.00", 8.52, 76.94),
    ("14/12/2026", "09.20.00", 0.0, 0.0),
    ("14/12/2026", "02.00.00", 8.52, 76.94),
    ("21/12/2026", "12.00.00", 28.61, 77.21),
    ("21/12/2026", "18.00.00", -33.87, 151.21),
    ("21/12/2026", "21.00.00", 51.51, -0.13),
    ("01/01/2000", "17.30.00", 8.52, 76.94),
]

ts = load.timescale()
eph = load("de440s.bsp")
earth, moon = eph["earth"], eph["moon"]


def skyfield_time(date_str, time_str):
    local = datetime.strptime(f"{date_str} {time_str}", "%d/%m/%Y %H.%M.%S")
    ut = local - timedelta(hours=UTC_OFFSET_HOURS)
    return ts.utc(ut.year, ut.month, ut.day, ut.hour, ut.minute, ut.second)


def skyfield_altaz(date_str, time_str, lat, lon):
    t = skyfield_time(date_str, time_str)
    observer = earth + wgs84.latlon(lat, lon)
    alt, az, _ = observer.at(t).observe(moon).apparent().altaz()
    return az.degrees, alt.degrees


def wrap(deg):
    return (deg + 180.0) % 360.0 - 180.0


# Step 1: time_utils, sidereal time
print("Step 1: time_utils (GMST)")
print(f"{'date':<11}{'time':<10}{'GMST ours':>12}{'GMST sky':>12}{'d GMST':>11}  result")
time_pass = 0
for date_str, time_str, _, _ in TEST_INPUTS:
    t = skyfield_time(date_str, time_str)
    gmst_sky = (t.gmst * 15) % 360
    _, gmst_ours = time_date(date_str, time_str)
    d = wrap(gmst_ours - gmst_sky)
    ok = abs(d) < TOL_GMST_DEG
    time_pass += ok
    print(f"{date_str:<11}{time_str:<10}{gmst_ours:>12.4f}{gmst_sky:>12.4f}{d:>+11.4f}  "
          f"{'PASS' if ok else 'FAIL'}")
print(f"\n{time_pass}/{len(TEST_INPUTS)} GMST within {TOL_GMST_DEG}°\n")

# Step 2: full pipeline, altitude and azimuth
print("Step 2: MOON_MAP (altitude and azimuth)")
print(f"{'date':<11}{'time':<10}{'lat':>8}{'lon':>9}"
      f"{'ours alt':>11}{'sky alt':>10}{'d alt':>9}"
      f"{'ours az':>10}{'sky az':>9}{'d az':>8}  result")
passed = 0
for date_str, time_str, lat, lon in TEST_INPUTS:
    ours_az, ours_alt = MOON_MAP(date_str, time_str, lat, lon)
    sky_az, sky_alt = skyfield_altaz(date_str, time_str, lat, lon)
    d_alt = ours_alt - sky_alt
    d_az = wrap(ours_az - sky_az)
    ok = abs(d_alt) < TOL_DEG and abs(d_az) < TOL_DEG
    passed += ok
    print(f"{date_str:<11}{time_str:<10}{lat:>8.2f}{lon:>9.2f}"
          f"{ours_alt:>11.4f}{sky_alt:>10.4f}{d_alt:>+9.4f}"
          f"{ours_az:>10.4f}{sky_az:>9.4f}{d_az:>+8.4f}  {'PASS' if ok else 'FAIL'}")
print(f"\n{passed}/{len(TEST_INPUTS)} within {TOL_DEG}°")
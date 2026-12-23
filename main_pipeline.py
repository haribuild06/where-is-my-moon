from datetime import datetime
import numpy as np

from time_utils import time_date
from moon_algorithm import meeus_moon
from coordinate import coordinate_transformation
from visualisation import plot_moon


def delta_t_seconds(date_str):
    given = datetime.strptime(date_str, "%d/%m/%Y")
    Y = given.year + ((given.month - 0.5) / 12)
    t = Y - 2000
    return 62.92 + 0.32217 * t + 0.005589 * t**2


def MOON_MAP(DATE_IO, TIME_IO, LAT_IO, LONG_IO):
    T, GMST = time_date(DATE_IO, TIME_IO)
    T = T + delta_t_seconds(DATE_IO) / (86400 * 36525)
    GEO_LONG, GEO_LAT, DISTANCE = meeus_moon(T)
    AZIMUTH, ALTITUDE = coordinate_transformation(GMST, T, LAT_IO, LONG_IO,
                                                  GEO_LAT, GEO_LONG, DISTANCE)
    return AZIMUTH, ALTITUDE


def moon_track(DATE_LOCAL, LAT_IO, LONG_IO, step_min=10):
    hours, az, alt = [], [], []
    for minutes in range(0, 24 * 60, step_min):
        h, m = divmod(minutes, 60)
        a, l = MOON_MAP(DATE_LOCAL, f"{h:02d}.{m:02d}.00", LAT_IO, LONG_IO)
        hours.append(minutes / 60)
        az.append(a)
        alt.append(l)
    return np.array(hours), np.array(az), np.array(alt)


if __name__ == "__main__":
    DATE_LOCAL = "23/12/2026"
    TIME_LOCAL = "19.35.00"
    LAT = 8.931694
    LON = 76.675333

    h, m, s = map(int, TIME_LOCAL.split("."))
    current_hour = h + m / 60 + s / 3600

    az_now, alt_now = MOON_MAP(DATE_LOCAL, TIME_LOCAL, LAT, LON)
    print(f"""
Date and time : {DATE_LOCAL}  {TIME_LOCAL}
Location : {LAT}, {LON}
Now: Azimuth {az_now:.2f}   Altitude {alt_now:.2f}""")

    hours, az, alt = moon_track(DATE_LOCAL, LAT, LON, step_min=10)
    plot_moon(hours, az, alt, current_hour, alt_now)
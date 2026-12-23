import numpy as np

# This is the coordinate transformation of geocentric ecplitic coordinates to topocentric altitude and azimuth

def coordinate_transformation(GMST,T,LAT,LONG,GEO_LAT,GEO_LONG,DISTANCE):
    # The in the inputs are in angle, and the function needs radains. MAke sure that degree is converted to radian.

    # 1. Input correction
    phi = np.deg2rad(LAT)
    lam = np.deg2rad(GEO_LONG)
    bet = np.deg2rad(GEO_LAT)
    LST_rad = np.deg2rad((GMST + LONG) % 360)
    height = 0.0
    # 2. Obliquity of ecliptic, e
    e = np.deg2rad(23.4392911 - 0.0130042*T - 0.00000016*T**2 + 0.000000504*T**3)

    # 3. Equatorial Coordinates
    ra = np.arctan2(np.sin(lam)*np.cos(e) - np.tan(bet)*np.sin(e), np.cos(lam)) # Right ascension
    dec = np.arcsin(np.sin(bet)*np.cos(e) + np.cos(bet)*np.sin(e)*np.sin(lam)) # Decliination

    # 4. Topocentric Parallex correction
    H = LST_rad - ra # hour angle
    sin_pi = 6378.14 / DISTANCE
    ba_const = 0.99664719
    u = np.arctan(ba_const*np.tan(phi))
    rho_sin = ba_const*np.sin(u) + (height/6378140)*np.sin(phi)
    rho_cos = np.cos(u) + (height/6378140)*np.cos(phi)
      # small correction on right ascension and declination
    delta_ra = np.arctan2(-rho_cos*sin_pi*np.sin(H), np.cos(dec) - rho_cos*sin_pi*np.cos(H))
    dec_p = np.arctan2((np.sin(dec)-rho_sin*sin_pi)*np.cos(delta_ra), np.cos(dec)- rho_cos*sin_pi*np.cos(H))

    # 5. altitude and azimuth
    ra_p = ra + delta_ra
    H_p = LST_rad - ra_p
        # calculating altitude and azimuth with the corrected right ascension
    altitude = np.arcsin(np.sin(phi)*np.sin(dec_p) + np.cos(phi)*np.cos(dec_p)*np.cos(H_p))
    azimuth = np.arctan2(np.sin(H_p), np.cos(H_p)*np.sin(phi) - np.tan(dec_p)*np.cos(phi))

    ALTITUDE = np.rad2deg(altitude)
    AZIMUTH = (np.rad2deg(azimuth) + 180) % 360

    return AZIMUTH, ALTITUDE
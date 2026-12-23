import numpy as np
from datetime import datetime

# This program combines all the subprogram into a single time utils which is the the time and date end of the program.
# I just copy - pasted the code from all the sub program into this. So i'm not going to comment out on every functions 
def time_date(date, time):
    # Date validation
    try:
        given_date = datetime.strptime(date, "%d/%m/%Y")
        day = given_date.day
        month = given_date.month
        year = given_date.year
    except ValueError:
        raise ValueError(f"ERROR!!\nCheck the input dates.")

    # Time validation
    try:
        given_time = datetime.strptime(time, "%H.%M.%S")
        hour = given_time.hour
        minute = given_time.minute
        second = given_time.second
    except ValueError:
        raise ValueError(f"ERROR!!\nCheck the input time")

    # local time to UT conversion, this version is only for IST
    UT_hour = hour - 5.0
    UT_minute = minute - 30
    UT_second = second - 0.0

    #delta_t
    Y = year + ((month - 0.5) / 12)    
    t = Y - 2000
    dt = 62.92 + 0.32217*t + 0.005589*(t**2)      

    #fractional_day 
    df = day + (UT_hour/24) + (UT_minute/1440) + (UT_second/86400)

    #julian_converter
    if (month == 1) or (month ==2):
         month = month + 12
         year = year - 1    
    a = year//100
    b = a // 4
    c = 2 - a + b
    JD = np.floor((365.25 * (year + 4716))) + np.floor(30.6001 * (month + 1)) + df + c  - 1524.5 

    #Julian_Ephemeris
    JDE = JD + (dt / 86400)

    #Greenwich_Mean_Sidereal_Time
    T = (JD - 2451545.0) / 36525.0
    gmst_in_degree = 280.46061837 + 360.98564736629 * (JD - 2451545.0) + 0.000387933 * (T**2) - ((T**3) /38710000)
    GMST = gmst_in_degree % 360

    return T, GMST

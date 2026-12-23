import numpy as np
import matplotlib.pyplot as plt

BG = "#474db3"
TEXT = "#c9d4e8"
GRID = "skyblue"
LINE = "#e6e6e6"
RED = "red"
YELLOW = "#f3f584"
BLUE = "#7fb3ff"


def _azimuth_at(hours, az, hour):
    """Azimuth at a given hour, interpolated from the track and unwrapped across north."""
    rad = np.unwrap(np.radians(np.asarray(az, dtype=float)))
    return np.degrees(np.interp(hour, np.asarray(hours, dtype=float), rad)) % 360


def _style(ax):
    ax.set_facecolor(BG)
    ax.title.set_color(TEXT)
    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)
    ax.tick_params(colors=TEXT)

# 1. Polar Plot : Azimuth of MOON
def _azimuth_panel(ax, current_az, current_alt):
    r = float(np.clip(90 - current_alt, 0, 90))
    theta = np.deg2rad(current_az)
    _style(ax)

    ax.set_title("Azimuth of MOON")
    ax.set_yticklabels([])
    ax.set_rlim(0, 90)
    ax.grid(True, alpha=0.5, color=GRID)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.deg2rad([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(["0° N", "NE", "90° E", "SE", "180° S", "SW", "270° W", "NW"],
                       color=TEXT)

    ax.plot([0, theta], [0, r], color=LINE, linestyle="--", linewidth=1.8)
    ax.scatter([theta], [r], s=450, facecolor=YELLOW,
               edgecolors="black", linewidths=1, zorder=5)

    # Red arc from north (0°) to the Moon's azimuth
    if r > 0 and current_az > 0:
        r_arc = min(28, 0.55 * r)
        arc = np.linspace(0, theta, 60)
        ax.plot(arc, np.full_like(arc, r_arc), color=RED, linewidth=1.8, zorder=4)
        ax.text(theta / 2, r_arc * 1.25, f"{current_az:.1f}°", ha="center", va="center",
                fontsize=10, fontweight="bold", color=RED)

# 2. Square Plot : Altitude of MOON
def _altitude_panel(ax, current_alt):
    z = 90 - current_alt
    _style(ax)

    ax.set_title("Altitude of MOON")
    ax.set_xlabel("Zenith")
    ax.set_ylabel("Altitude (°)")
    ax.grid(True, alpha=0.5, color=GRID)
    ax.set_xlim(0, 90)
    ax.set_ylim(0, 90)
    ax.set_box_aspect(1)

    ax.plot([0, z], [0, current_alt], color=LINE, linestyle="-.", linewidth=1.8, zorder=3)
    ax.axhline(current_alt, color=LINE, linestyle=":", linewidth=1.5)
    ax.scatter([z], [current_alt], s=600, facecolor=YELLOW,
               edgecolor="black", linewidth=1.5, zorder=5)

    # Red arc from 0 to the Moon's point
    if current_alt > 0:
        hyp = np.hypot(z, current_alt)
        alpha = np.arctan2(current_alt, z)
        r_arc = min(28, 0.55 * hyp)
        ang = np.linspace(0, alpha, 60)
        ax.plot(r_arc * np.cos(ang), r_arc * np.sin(ang), color=RED, linewidth=1.8, zorder=4)
        lr = r_arc * 1.25
        ax.text(lr * np.cos(alpha / 2), lr * np.sin(alpha / 2),
                f"{np.degrees(alpha):.1f}°", ha="center", va="center",
                fontsize=10, fontweight="bold", color=RED)

# 3. Rectanglur Plot : Path of MOON
def _time_panel(ax, hours, alt, current_hour, current_alt):
    _style(ax)

    ax.set_title("Path of MOON on the day")
    ax.set_xlabel("Time (hours, IST)")
    ax.set_ylabel("Altitude (°)")
    ax.grid(True, alpha=0.5, color=GRID)
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 3))
    ax.set_ylim(-90, 90)

    # Horizon line in red, with small labels above and below it
    ax.axhline(0, color=RED, linewidth=1.5)
    ax.text(0.2, 4, "above horizon", fontsize=7, color=TEXT, va="bottom")
    ax.text(0.2, -4, "below horizon", fontsize=7, color=TEXT, va="top")

    ax.plot(hours, alt, color=BLUE, linewidth=1.8)

    # Current time marker, labelled with the hour and minute
    ax.axvline(current_hour, color=LINE, linestyle=":", linewidth=1.2)
    total_minutes = int(round(current_hour * 60))
    hh, mm = divmod(total_minutes, 60)
    ax.text(current_hour, 75, f"{hh:02d}:{mm:02d} IST", ha="center", va="center",
            fontsize=9, color="black",
            bbox=dict(facecolor=YELLOW, edgecolor="none", pad=2))
    ax.scatter([current_hour], [current_alt], s=450, color=YELLOW,
               edgecolor="black", zorder=5)

    # Horizontal dotted line at the current altitude, labelled at the right edge
    ax.axhline(current_alt, color=LINE, linestyle=":", linewidth=1.2)
    ax.text(23.5, current_alt, f"{current_alt:.1f}°", ha="right", va="center",
            fontsize=9, color="black",
            bbox=dict(facecolor=YELLOW, edgecolor="none", pad=2))


def plot_moon(hours, az, alt, current_hour, current_alt):
    """
    hours: local (IST) hours of the track, 0 to 24
    az, alt: azimuth and altitude arrays in degrees, same length as hours
    current_hour: local (IST) hour of the moment you asked about
    current_alt: altitude at that moment; zero or below means the Moon is not visible
    """
    hours = np.asarray(hours, dtype=float)
    az = np.asarray(az, dtype=float)
    alt = np.asarray(alt, dtype=float)

    if current_alt <= 0:
        fig, ax_c = plt.subplots(figsize=(13, 5), layout="constrained")
        fig.patch.set_facecolor(BG)
        _time_panel(ax_c, hours, alt, current_hour, current_alt)
        fig.suptitle("Moon is not visible at your location at this time",
                     color=TEXT, fontsize=12)
        plt.show()
        return fig, ax_c

    current_az = _azimuth_at(hours, az, current_hour)

    fig, axd = plt.subplot_mosaic(
        "AB;CC",
        figsize=(13, 10),
        per_subplot_kw={"A": {"projection": "polar"}},
        layout="constrained",
    )
    fig.patch.set_facecolor(BG)

    _azimuth_panel(axd["A"], current_az, current_alt)
    _altitude_panel(axd["B"], current_alt)
    _time_panel(axd["C"], hours, alt, current_hour, current_alt)

    fig.suptitle(f"Moon visibility   azimuth {current_az:.1f}°   altitude {current_alt:.1f}°",
                 color=TEXT, fontsize=12)
    plt.show()
    return fig, axd
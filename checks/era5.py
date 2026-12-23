import sys
import xarray as xr

ds = xr.open_dataset(sys.argv[1])
time = next((ds[n] for n in ("valid_time", "time") if n in ds.coords), None)
level = next((ds[n] for n in ("pressure_level", "level", "isobaricInhPa", "plev") if n in ds.coords), None)
if time is None or level is None:
    sys.exit("No time or pressure-level coordinate found; check by hand")
hpa = level / 100 if level.attrs.get("units") == "Pa" else level
years = sorted({int(y) for y in time.dt.year.values.ravel() if 2000 <= y <= 2006})
high = sorted(float(p) for p in hpa.values.ravel() if p <= 250)
print("Affected years:", years or "none")
print("Levels at or above 250 hPa (altitude):", high or "none")
print("Review needed:", bool(years and high))

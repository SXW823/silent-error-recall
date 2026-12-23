import cdsapi
c = cdsapi.Client()
c.retrieve("reanalysis-era5-pressure-levels", {"variable": "temperature", "year": ["2003", "2010"], "pressure_level": ["50", "500"]}, "o.nc")

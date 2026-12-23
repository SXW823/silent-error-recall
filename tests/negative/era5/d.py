import cdsapi
c = cdsapi.Client()
c.retrieve("reanalysis-era5-pressure-levels", {"variable": "temperature", "year": ["2003"], "pressure_level": ["850"]}, "a.nc")
c.retrieve("reanalysis-era5-pressure-levels", {"variable": "temperature", "year": ["2015"], "pressure_level": ["50"]}, "b.nc")

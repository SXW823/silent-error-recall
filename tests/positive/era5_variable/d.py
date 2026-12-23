import cdsapi
product = "reanalysis-era5-pressure-levels"
cdsapi.Client().retrieve(product, request(2006), "o.nc")

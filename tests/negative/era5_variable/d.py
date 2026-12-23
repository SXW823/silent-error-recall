import cdsapi
product = "reanalysis-era5-single-levels"
cdsapi.Client().retrieve(product, request(2006), "o.nc")

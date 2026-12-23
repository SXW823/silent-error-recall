# Usage, from the repository root: python tests/checks/real/era5_real.py (needs xarray, zarr, netCDF4, aiohttp)
import subprocess, sys
import xarray as xr
ds=xr.open_zarr("https://storage.googleapis.com/weatherbench2/datasets/era5/1959-2023_01_10-6h-64x32_equiangular_conservative.zarr",consolidated=True)
for n,t,l in [("a","2003-01-01",slice(None)),("b","2010-01-01",slice(None)),("c","2003-01-01",slice(500,1000)),("d","1999-12-31T00",slice(None))]:
    d=ds[["temperature"]].sel(level=l).sel(time=slice(t,None)).isel(time=slice(0,8)).load(); 
    for v in d.variables.values(): v.encoding={}
    d.to_netcdf(f"real_{n}.nc"); print(n,str(d.time.values[0])[:13],d.sizes, subprocess.run([sys.executable,"checks/era5.py",f"real_{n}.nc"],capture_output=True,text=True).stdout)

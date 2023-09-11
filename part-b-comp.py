import argparse

import xarray as xr
import matplotlib.pyplot as plt


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("am3", nargs="?", default="GFDL_am3_cli_2009_01.nc")
parser.add_argument("am4", nargs="?", default="GFDL_am4_cli_2009_01.nc")
args = parser.parse_args()

with xr.open_dataset(args.am3) as source:
    ds_am3 = source.load()

ds_am3 = ds_am3.rename({old: new for old, new in
    {"plevDim": "plev", "latDim": "lat", "lonDim": "lon"}.items()
    if old in ds_am3.dims})
ds_am3 = ds_am3.assign_coords(plev=ds_am3.plev.values, lat=ds_am3.lat.values, lon=ds_am3.lon.values)
if "time" in ds_am3.dims:
    ds_am3 = ds_am3.squeeze("time", drop=True)

with xr.open_dataset(args.am4) as source:
    ds_am4 = source.load()

ds_am4 = ds_am4.rename({old: new for old, new in
    {"plevDim": "plev", "latDim": "lat", "lonDim": "lon"}.items()
    if old in ds_am4.dims})
ds_am4 = ds_am4.assign_coords(plev=ds_am4.plev.values, lat=ds_am4.lat.values, lon=ds_am4.lon.values)
if "time" in ds_am4.dims:
    ds_am4 = ds_am4.squeeze("time", drop=True)

ds_am3, ds_am4 = xr.align(ds_am3, ds_am4, join="exact")

# zonal (longitude) mean for each dataset
cli_zonal_am3 = ds_am3.cli.mean(dim='lon')
cli_zonal_am4 = ds_am4.cli.mean(dim='lon')


# diff in zonal means(AM3 minus AM4)
diff_zonal = (cli_zonal_am3 - cli_zonal_am4).transpose('plev', 'lat')
limit = float(abs(diff_zonal).max()) or 1.0


# lat vs. plev plot
plt.figure(figsize=(8, 6))
mesh = plt.pcolormesh(diff_zonal.lat, diff_zonal.plev, diff_zonal,
                       shading='auto', cmap='bwr', vmin=-limit, vmax=limit)
plt.gca().invert_yaxis() 
plt.xlabel('Latitude')
plt.ylabel('Pressure (hPa)')
plt.title('Difference in Zonal Mean Cloud Ice (AM3 - AM4)')
plt.colorbar(mesh, label='cli difference (units)')
plt.tight_layout()
plt.show()

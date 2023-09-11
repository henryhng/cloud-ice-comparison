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

# avg cli over lat and long
cli_profile_am3 = ds_am3.cli.mean(dim=['lat', 'lon'])
cli_profile_am4 = ds_am4.cli.mean(dim=['lat', 'lon'])


# diff. between two datsets (AM3 - AM4)
diff_profile = cli_profile_am3 - cli_profile_am4


# cli vs. pressure
plt.figure(figsize=(6, 8))
plt.plot(diff_profile, diff_profile.plev, marker='o', label='AM3 - AM4')
plt.axvline(0, color='gray', linestyle='--', linewidth=1)
plt.gca().invert_yaxis() 
plt.xlabel('cli Difference (units)')
plt.ylabel('Pressure (hPa)')
plt.title('Vertical Profile Difference of Cloud Ice (cli)')
plt.legend()
plt.tight_layout()
plt.show()

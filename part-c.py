# Cloud Ice Profiles - cli versus pressure

import argparse

import xarray as xr
import matplotlib.pyplot as plt


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("am3", nargs="?", default="GFDL_am3_cli_2009_01.nc")
args = parser.parse_args()

with xr.open_dataset(args.am3) as source:
    ds = source.load()

ds = ds.rename({old: new for old, new in
    {"plevDim": "plev", "latDim": "lat", "lonDim": "lon"}.items()
    if old in ds.dims})
ds = ds.assign_coords(plev=ds.plev.values, lat=ds.lat.values, lon=ds.lon.values)
if "time" in ds.dims:
    ds = ds.squeeze("time", drop=True)

# average cli over lat & long
cli_profile = ds.cli.mean(dim=['lat', 'lon'])


# how cli changes in height vs pressure
plt.figure(figsize=(6, 8))
plt.plot(cli_profile, cli_profile.plev, marker='o')
plt.gca().invert_yaxis()  # invert
plt.xlabel('Average cli (units)')
plt.ylabel('Pressure (hPa)')
plt.title('Vertical Profile of Cloud Ice (cli)')
plt.tight_layout()
plt.show()

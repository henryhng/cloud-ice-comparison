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

pressure_levels = [150, 600, 900]


# computing differences as a simple subtraction operation between 2 values
diff_cli = ds_am3.cli - ds_am4.cli


limit = float(abs(diff_cli.sel(plev=pressure_levels, method='nearest')).max()) or 1.0

# subplots, 1 row 3 columns for each pressure level
fig, axs = plt.subplots(1, 3, figsize=(22, 6))


for ax, p in zip(axs, pressure_levels):
   diff_slice = diff_cli.sel(plev=p, method='nearest').transpose('lat', 'lon')
  
   mesh = ax.pcolormesh(ds_am3.lon, ds_am3.lat, diff_slice,
                        shading='auto', cmap='bwr', vmin=-limit, vmax=limit)
   ax.set_title(f'Difference (AM3 - AM4) at {float(diff_slice.plev):g} hPa')
   ax.set_xlabel('Longitude')
   ax.set_ylabel('Latitude')
   fig.colorbar(mesh, ax=ax, orientation='vertical', label='cli difference (units)')


plt.tight_layout()
plt.show()

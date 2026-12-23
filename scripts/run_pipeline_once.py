import sys

sys.path.insert(0, "orchestration")  # run from repo root
import dagster as dg
from maple_dagster import defs

assets = list(defs.assets)
res = dg.materialize(assets, resources=defs.resources, raise_on_error=False)
print("SUCCESS" if res.success else "FAILED")
for e in res.get_asset_materialization_events():
    print(e.asset_key.to_user_string())

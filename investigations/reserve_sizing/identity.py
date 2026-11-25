"""Check the historical frozen-boundary predictor in its original runtime."""
import json
from atmo_scoops.transient.io import read_result
from .reduced import SOURCE,predict

if __name__=='__main__':
    source=read_result(SOURCE)
    result=predict(source,125.)
    print(json.dumps(dict(initial_kg=result['initial_kg'],
        source_initial_kg=source['inputs']['design']['gas_reserve_kg'],
        predicted_catch_s=result['predicted_catch_s'],
        source_catch_s=source['reserve_events'][0]['time_s'])))

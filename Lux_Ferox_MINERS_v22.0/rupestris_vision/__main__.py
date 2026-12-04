import argparse,json
from .engine import run,analyze_file
p=argparse.ArgumentParser();p.add_argument('image',nargs='?');a=p.parse_args()
print(json.dumps(analyze_file(a.image) if a.image else run(),indent=2,allow_nan=False))

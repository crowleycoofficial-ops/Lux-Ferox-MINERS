import argparse,json
from pathlib import Path
from .engine import run

def main():
    p=argparse.ArgumentParser(description='Fixed passive thermal coarse-graining laboratory'); p.add_argument('request',type=Path); a=p.parse_args()
    if a.request.stat().st_size>4096: p.error('request too large')
    print(json.dumps(run(json.loads(a.request.read_text())),indent=2,allow_nan=False))
if __name__=='__main__': main()

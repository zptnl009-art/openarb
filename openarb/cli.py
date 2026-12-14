import argparse
import json
from dataclasses import asdict
from pathlib import Path
from .adapters import CsvSource
from .core import Settings, scan
from .replay import replay
from .stress import stress_report

DEMO = Path(__file__).with_name('demo.csv')

def serialize(value):
    return json.dumps(value, default=str, indent=2)

def main(argv=None):
    parser = argparse.ArgumentParser(description='OpenArb — simulation only')
    parser.add_argument('command', choices=['scan','replay','stress','serve'])
    parser.add_argument('--csv', type=Path, default=DEMO)
    parser.add_argument('--quantity', default='1')
    parser.add_argument('--slippage-bps', default='5')
    parser.add_argument('--fixed-cost', default='2')
    parser.add_argument('--min-net', default='0')
    parser.add_argument('--stress-slippage-bps', default='10')
    parser.add_argument('--stress-fixed-cost', default='5')
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args(argv)
    try:
        settings = Settings(args.quantity,args.slippage_bps,args.fixed_cost,args.min_net)
        quotes = CsvSource(args.csv).quotes()
        if args.command == 'serve':
            from .server import serve
            serve(quotes,settings,args.port,source='Synthetic demo' if args.csv == DEMO else 'User-provided CSV')
        elif args.command == 'stress':
            print(serialize(stress_report(quotes, settings, args.stress_slippage_bps, args.stress_fixed_cost)))
        elif args.command == 'replay':
            print(serialize([{'timestamp':t,'opportunities':[asdict(o) for o in rows]} for t,rows in replay(quotes,settings)]))
        else:
            now = max((q.timestamp for q in quotes),default=0)
            print(serialize({'mode':'historical snapshot, not live','timestamp':now,'opportunities':[asdict(o) for o in scan(quotes,settings,now)]}))
    except (ValueError,OSError) as exc:
        parser.error(str(exc))

if __name__ == '__main__':
    main()

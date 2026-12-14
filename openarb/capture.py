"""Opt-in, one-shot public ETH/USD book capture. No accounts or trading."""
import argparse
import csv
import io
import json
import time
from dataclasses import asdict
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import URLError
from .core import Quote, number

COINBASE = 'https://api.exchange.coinbase.com/products/ETH-USD/book?level=1'
KRAKEN = 'https://api.kraken.com/0/public/Depth?pair=ETHUSD&count=1'
URLS = (COINBASE, KRAKEN)
MAX_BYTES = 256 * 1024
FIELDS = ('timestamp','venue','market','bid','ask','bid_size','ask_size','fee_bps','network','kind')

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def public_json(url):
    if url not in URLS:
        raise ValueError('unsupported public endpoint')
    request = Request(url, headers={'Accept':'application/json','User-Agent':'OpenArbResearch/0.1'})
    try:
        with build_opener(NoRedirect()).open(request, timeout=3) as response:
            raw = response.read(MAX_BYTES + 1)
    except (URLError, TimeoutError, OSError) as exc:
        raise ValueError('public book request failed; do not retry in a tight loop') from exc
    if len(raw) > MAX_BYTES:
        raise ValueError('public response exceeds size limit')
    try:
        return json.loads(raw)
    except (ValueError, UnicodeError) as exc:
        raise ValueError('invalid public JSON response') from exc

def normalize(venue, payload, timestamp, fee_bps):
    try:
        if venue == 'Coinbase':
            if payload.get('auction_mode') or payload.get('auction_state') not in (None, 'complete'):
                raise ValueError('auction book is not a continuous market quote')
            book = payload
        elif venue == 'Kraken':
            if payload.get('error') != []:
                raise ValueError('Kraken returned an error')
            result = payload['result']
            if len(result) != 1:
                raise ValueError('unexpected Kraken pair count')
            key, book = next(iter(result.items()))
            if key not in ('XETHZUSD','ETHUSD','ETH/USD'):
                raise ValueError('unexpected Kraken pair')
        else:
            raise ValueError('unsupported venue')
        bid, ask = book['bids'][0], book['asks'][0]
        if len(bid) < 2 or len(ask) < 2:
            raise ValueError('incomplete price level')
        if not all(isinstance(v, str) for v in (bid[0],bid[1],ask[0],ask[1])):
            raise ValueError('book prices and sizes must be decimal strings')
        return Quote(timestamp,venue,'ETH/USD',bid[0],ask[0],bid[1],ask[1],fee_bps,'cex-custodial','cex')
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise ValueError('malformed public order book') from exc

def capture(coinbase_fee, kraken_fee, *, fetch=public_json, wall=time.time, clock=time.monotonic):
    fees = [number(x,'fee_bps') for x in (coinbase_fee,kraken_fee)]
    if any(not 0 <= x < 10000 for x in fees):
        raise ValueError('fees must be in [0,10000) bps')
    start = clock()
    observed = []
    for venue, url, fee in zip(('Coinbase','Kraken'),URLS,fees):
        payload = fetch(url)
        receipt = wall()
        observed.append((venue,url,fee,payload,receipt))
    elapsed = clock()-start
    if not 0 <= elapsed <= 5:
        raise ValueError('capture took longer than five seconds; discard this batch')
    first, last = observed[0][-1], observed[-1][-1]
    if not 0 <= last-first <= 5:
        raise ValueError('receipt clocks inconsistent; discard this batch')
    # Common batch timestamp for replay; real receipt times are separate metadata.
    stamp = int(last)
    quotes = [normalize(venue,payload,stamp,fee) for venue,url,fee,payload,receipt in observed]
    return quotes, {
        'schema_version': 1, 'market': 'ETH/USD', 'network': 'cex-custodial',
        'timestamp_kind': 'local batch receipt, not exchange event time',
        'batch_timestamp': stamp, 'elapsed_seconds': elapsed,
        'sources': [{'venue': venue,'url':url,'received_unix_seconds': receipt,
                     'assumed_fee_bps':str(fee)} for venue,url,fee,payload,receipt in observed],
    }

def csv_text(quotes):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream,fieldnames=FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(asdict(q) for q in quotes)
    return stream.getvalue()

def main(argv=None):
    parser = argparse.ArgumentParser(description='Capture one public ETH/USD order book batch')
    parser.add_argument('--coinbase-fee-bps',required=True)
    parser.add_argument('--kraken-fee-bps',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args(argv)
    try:
        if args.output.exists():
            raise ValueError('output already exists; choose a new path')
        quotes, metadata = capture(args.coinbase_fee_bps,args.kraken_fee_bps)
        with args.output.open('x',encoding='utf-8',newline='') as f:
            f.write(csv_text(quotes))
        print(json.dumps(metadata,indent=2))
    except (ValueError,OSError) as exc:
        parser.error(str(exc))

if __name__ == '__main__':
    main()

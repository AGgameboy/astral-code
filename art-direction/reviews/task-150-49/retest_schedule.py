"""Run the unmodified schedule assertions and continue collecting after a failed width."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
import traceback

from playwright.sync_api import sync_playwright
from check_schedule import Quiet, run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--headed', action='store_true')
    parser.add_argument('--growth-both', action='store_true')
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.root)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        b=pw.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=not args.headed)
        print('WebKit',b.version,'headed',args.headed,flush=True)
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        if args.growth_both:
            url+='?growthTrial=both'
        failed=False
        for width in (390,320,768):
            try:
                run(b,url,width,args.out if width==390 else None)
            except Exception:
                print('FAIL at width',width,flush=True)
                traceback.print_exc()
                failed=True
        b.close()
    return int(failed)


if __name__=='__main__':
    raise SystemExit(main())

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\acc\rp2350\tmp\easyeda2kicad")
from easyeda2kicad.easyeda.easyeda_api import EasyedaApi


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("keyword")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()

    api = EasyedaApi(use_cache=False)
    result = api.search_jlcpcb_components(args.keyword, page_size=args.limit)
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()

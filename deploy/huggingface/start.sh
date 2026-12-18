#!/bin/sh
# Start of the Space: the law pack, the rulings and the small reranker are downloaded (the Space's disk is emptied at each
# restart), then Sanad starts in public mode. Every download is checked (SHA-256, and the publisher's signature for the law).
set -e
cd /app/backend
export LEGALRAG_LAWPACK_PUBLIC_KEY_HEX="$(python -c 'import json;print(json.load(open("pack_release.json"))["public_key_hex"])')"
echo "== law pack"
python tools/install_pack.py --release pack_release.json
echo "== court rulings"
python -m legalrag.pro.rulings_update || echo "rulings not installed: answers use the law alone"
echo "== small reranker"
python -m legalrag.fetch_models --small-reranker || echo "small reranker not installed: results sorted by keywords"
echo "== Sanad (public mode)"
exec legalrag

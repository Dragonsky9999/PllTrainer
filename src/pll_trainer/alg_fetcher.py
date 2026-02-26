import re
import json
from urllib.request import urlopen, Request

ALGDB_BASE = "https://www.speedsolving.com/wiki/index.php/Special:MediaWikiAlgDB?mode=view&view=default&puzzle=3&group={}"

MOVE_RE = re.compile(r"^[URFDLBurfdlbMESxyzMES'2()]+$")


from html.parser import HTMLParser

def _parse_algdb_html(html_text):
    # Use HTMLParser to walk the document and capture name/algorithm pairs
    class Parser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.entries = {}
            self.text_stack = []

        def handle_starttag(self, tag, attrs):
            if tag == 'td':
                self.text_stack = []

        def handle_data(self, data):
            txt = data.strip()
            if txt:
                self.text_stack.append(txt)

        def handle_comment(self, data):
            alg = data.strip()
            # find last non-empty text as name
            name = None
            for t in reversed(self.text_stack):
                if t and not t.isdigit():
                    name = t
                    break
            if not name:
                name = f"case_{len(self.entries)+1}"
            self.entries[name] = ' '.join(alg.split())

    p = Parser()
    p.feed(html_text)
    if p.entries:
        # filter out non-alg entries
        clean = {}
        for name,alg in p.entries.items():
            if re.fullmatch(r"[URFDLBurfdlbMESxyz'2() \t]+", alg):
                clean[name] = alg
        return clean
    # fallback to simple regex if parser failed
    entries = {}
    for m in re.finditer(r"#\s*(\d+)\s+([^|\n]+)", html_text):
        idx = m.group(1)
        rest = m.group(2).strip()
        tokens = rest.split()
        alg_tokens = []
        name_tokens = []
        for t in tokens:
            tt = t.strip()
            if re.match(r"^[URFDLBurfdlbMESxyzMES0-9'()]+$", tt):
                alg_tokens.append(tt)
            else:
                name_tokens.append(tt)
        alg = ' '.join(alg_tokens).strip()
        name = ' '.join(name_tokens).strip()
        if not name:
            name = f"case_{idx}"
        entries[name] = alg
    return entries


def fetch_and_save(group: str, out_path: str):
    url = ALGDB_BASE.format(group)
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; PllTrainer/1.0)"})
    with urlopen(req) as r:
        html = r.read().decode('utf-8', errors='ignore')
    # save raw html for inspection
    try:
        with open(out_path + '.raw.html', 'w', encoding='utf-8') as rh:
            rh.write(html)
    except Exception:
        pass
    entries = _parse_algdb_html(html)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
    return entries


def load_local(path: str):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print('Usage: python alg_fetcher.py PLL|OLL out.json')
        raise SystemExit(1)
    group = sys.argv[1]
    out = sys.argv[2]
    print(f'Fetching {group}...')
    entries = fetch_and_save(group, out)
    print(f'Saved {len(entries)} entries to {out}')

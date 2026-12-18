#!/usr/bin/env python3
"""Load /call-tracking.js on the EU pages that still send click_tel / click_whatsapp.

The 45 concelhos/*.html pages and blog/index.html call the old inline helpers
(onclick="window.trackTelClick&&trackTelClick(...)"), which send click_tel and
click_whatsapp. Every other EU page loads /call-tracking.js, which sends phone_click
and whatsapp_click and turns those helpers into no-ops (one event per click).
add_call_tracking_villages.py skips concelhos/ and blog/; this lot covers them with
the same one-line tag before </head>. The old concelhos template
tools/enrich_concelhos.py does not load the tag either; it is not part of this lot.

Idempotent. Usage: python3 scripts/add_call_tracking_concelhos_20261218.py [--check]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_call_tracking_villages import fix_bytes  # noqa: E402

def targets():
    for f in sorted(os.listdir('concelhos')):
        if f.endswith('.html'):
            yield os.path.join('concelhos', f)
    yield 'blog/index.html'


def fix_for(name, text):
    """Return the fixed text of one file (used by lot_manifest.py)."""
    if name.endswith('.html') and (name.startswith('concelhos/') or name == 'blog/index.html'):
        return fix_bytes(text.encode('utf-8'))[0].decode('utf-8')
    return text


def main(argv):
    check = '--check' in argv
    todo = 0
    for p in targets():
        with open(p, encoding='utf-8') as fh:
            old = fh.read()
        new = fix_for(p, old)
        if new != old:
            todo += 1
            if not check:
                with open(p, 'w', encoding='utf-8', newline='') as fh:
                    fh.write(new)
    print('files to fix: %d%s' % (todo, '' if check else ' (written)'))
    return 1 if (check and todo) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

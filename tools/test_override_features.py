"""Verify overrides/eboot.json features stay in sync with Vita3K's expected_eboot_features."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    overrides = json.loads((ROOT / 'overrides' / 'eboot.json').read_text(encoding='utf-8'))
    override_features = list(overrides.get('features', []))
    header = (ROOT / 'third_party' / 'vita3k' / 'vita3k' / 'games' / 'ss-delta' / 'native_resolution.h').read_text(
        encoding='utf-8')
    m = re.search(r'expected_eboot_features\s*=\s*\{([^}]+)\}', header, re.S)
    if not m:
        sys.exit('expected_eboot_features not found in native_resolution.h')
    expected_features = re.findall(r'"([^"]+)"', m.group(1))
    if override_features != expected_features:
        sys.exit(
            f'eboot feature mismatch:\n'
            f'  overrides/eboot.json: {override_features}\n'
            f'  native_resolution.h:  {expected_features}'
        )
    print(f'PASS override features match ({len(override_features)} features): {", ".join(override_features)}')


if __name__ == '__main__':
    main()

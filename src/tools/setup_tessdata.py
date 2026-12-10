import sys
import urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'tessdata_best' / 'por.traineddata'
URL = 'https://github.com/tesseract-ocr/tessdata_best/raw/main/por.traineddata'

def main() -> int:
    if TARGET.is_file() and TARGET.stat().st_size > 1000000:
        print(f'{TARGET} already exists')
        return 0
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    partial = TARGET.with_suffix('.part')
    print(f'downloading {URL}')
    try:
        urllib.request.urlretrieve(URL, partial)
    except Exception as error:
        print(f'download error: {error}', file=sys.stderr)
        return 1
    partial.replace(TARGET)
    print(f'saved to {TARGET} ({TARGET.stat().st_size} bytes)')
    return 0
if __name__ == '__main__':
    raise SystemExit(main())

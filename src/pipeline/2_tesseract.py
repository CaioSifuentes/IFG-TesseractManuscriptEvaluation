import csv
import hashlib
import os
import shutil
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'output' / '1_processed'
OUTPUT = ROOT / 'output' / '2_tesseract'
TESSDATA_BEST = ROOT / 'tessdata_best'
LANG = 'por'
OEM = 1
PSM = 6
THRESHOLD_METHOD = 2
THRESHOLD_WINDOW = 0.5
THRESHOLD_KFACTOR = 0.34
EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff', '.webp'}

def find_tesseract():
    if (executable := shutil.which('tesseract')):
        return executable
    candidate = Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs' / 'Tesseract-OCR' / 'tesseract.exe'
    if candidate.is_file():
        return str(candidate)
    raise SystemExit('Tesseract not found. Install it or add it to PATH.')

def model_arguments():
    path = TESSDATA_BEST / f'{LANG}.traineddata'
    if path.is_file():
        return (['--tessdata-dir', str(TESSDATA_BEST)], 'tessdata_best', path)
    print('warning: src/tessdata_best/por.traineddata not found; using the system por model (run tools/setup_tessdata.py).')
    return ([], 'system', None)

def main():
    executable = find_tesseract()
    model_params, model_label, model_path = model_arguments()
    model_sha = hashlib.sha256(model_path.read_bytes()).hexdigest() if model_path else 'system model'
    print(f'Model: {LANG} ({model_label})')
    if model_path:
        print(f'File: {model_path}')
        print(f'SHA256: {model_sha}')
    print(f'PSM {PSM} | Sauvola method {THRESHOLD_METHOD}, window {THRESHOLD_WINDOW}, kfactor {THRESHOLD_KFACTOR}')
    images = sorted((path for path in INPUT.rglob('*') if path.suffix.lower() in EXTENSIONS and (not path.stem.endswith('_bin'))))
    rows = []
    for index, image in enumerate(images, start=1):
        relative = image.relative_to(INPUT)
        base = OUTPUT / relative.parent / relative.stem
        base.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([executable, str(image), str(base), '-l', LANG, '--oem', str(OEM), '--psm', str(PSM)] + model_params + ['-c', f'thresholding_method={THRESHOLD_METHOD}', '-c', f'thresholding_window_size={THRESHOLD_WINDOW}', '-c', f'thresholding_kfactor={THRESHOLD_KFACTOR}', 'txt', 'tsv'], check=True, capture_output=True)
        with base.with_suffix('.tsv').open(encoding='utf-8') as handle:
            confidences = [float(row['conf']) for row in csv.DictReader(handle, delimiter='\t') if row['level'] == '5' and row['text'].strip() and (float(row['conf']) >= 0)]
        confidence = sum(confidences) / len(confidences) if confidences else 0.0
        rows.append((relative.as_posix(), len(confidences), confidence))
        print(f'[{index}/{len(images)}] {relative}: {len(confidences)} words, {confidence:.1f}%')
    with (OUTPUT / 'summary.tsv').open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.writer(handle, delimiter='\t')
        writer.writerow(['file', 'words', 'mean_confidence'])
        writer.writerows(((name, words, f'{confidence:.2f}') for name, words, confidence in rows))
    version = subprocess.run([executable, '--version'], capture_output=True, text=True).stdout.splitlines()[0]
    (OUTPUT / 'execution.txt').write_text('\n'.join([version, f'Model: {LANG} ({model_label})', f"Model file: {model_path or 'system model'}", f'Model SHA256: {model_sha}', f'OEM: {OEM} (LSTM)', f'PSM: {PSM}', f'Internal binarization: Sauvola (method {THRESHOLD_METHOD}), window {THRESHOLD_WINDOW}, kfactor {THRESHOLD_KFACTOR}', f'Command: tesseract <image> <output> -l {LANG} --oem {OEM} --psm {PSM} -c thresholding_method={THRESHOLD_METHOD} -c thresholding_window_size={THRESHOLD_WINDOW} -c thresholding_kfactor={THRESHOLD_KFACTOR} txt tsv', 'Preprocessing: src/pipeline/1_preprocess.py (grayscale, fixed margins and border)']) + '\n', encoding='utf-8')
    print(f'{len(rows)} image(ns), {sum((row[1] for row in rows))} words.')
if __name__ == '__main__':
    main()

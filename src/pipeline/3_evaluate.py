import csv
import re
import unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'data' / 'reference' / '5_RedesRecorrentes'
OCR = ROOT / 'output' / '2_tesseract' / '5_RedesRecorrentes'
OUTPUT = ROOT / 'output' / 'evaluation' / '5_RedesRecorrentes'

def normalize(text):
    text = unicodedata.normalize('NFKD', text)
    text = ''.join((char for char in text if not unicodedata.combining(char)))
    text = text.lower()
    return ' '.join(re.sub('[^a-z0-9]+', ' ', text).split())

def count_edits(reference, hypothesis):
    rows, columns = (len(reference), len(hypothesis))
    dp = [[0] * (columns + 1) for _ in range(rows + 1)]
    for i in range(rows + 1):
        dp[i][0] = i
    for j in range(columns + 1):
        dp[0][j] = j
    for i in range(1, rows + 1):
        for j in range(1, columns + 1):
            cost = 0 if reference[i - 1] == hypothesis[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    substitutions = deletions = insertions = 0
    i, j = (rows, columns)
    while i or j:
        if i and j and (reference[i - 1] == hypothesis[j - 1]) and (dp[i][j] == dp[i - 1][j - 1]):
            i -= 1
            j -= 1
        elif i and j and (dp[i][j] == dp[i - 1][j - 1] + 1):
            substitutions += 1
            i -= 1
            j -= 1
        elif i and dp[i][j] == dp[i - 1][j] + 1:
            deletions += 1
            i -= 1
        else:
            insertions += 1
            j -= 1
    return (substitutions, deletions, insertions)

def main():
    rows = []
    totals = {'chars': 0, 'words': 0, 'char_sub': 0, 'char_del': 0, 'char_ins': 0, 'word_sub': 0, 'word_del': 0, 'word_ins': 0}
    ocr_files = sorted(OCR.glob('*.txt'))
    for index, ocr_path in enumerate(ocr_files, start=1):
        name = ocr_path.stem.removesuffix('_gray')
        reference_path = REFERENCE / f'{name}.txt'
        if not reference_path.is_file():
            print(f'{name}: reference missing, skipping')
            continue
        reference_text = '\n'.join((line for line in reference_path.read_text(encoding='utf-8-sig').splitlines() if not line.lstrip().startswith('#')))
        reference = normalize(reference_text)
        hypothesis = normalize(ocr_path.read_text(encoding='utf-8', errors='replace'))
        reference_chars = reference.replace(' ', '')
        hypothesis_chars = hypothesis.replace(' ', '')
        reference_words = reference.split()
        hypothesis_words = hypothesis.split()
        if not reference_chars:
            print(f'{name}: empty reference, skipping')
            continue
        char_sub, char_del, char_ins = count_edits(reference_chars, hypothesis_chars)
        word_sub, word_del, word_ins = count_edits(reference_words, hypothesis_words)
        cer = (char_sub + char_del + char_ins) / len(reference_chars)
        wer = (word_sub + word_del + word_ins) / len(reference_words)
        rows.append({'image': name, 'reference_chars': len(reference_chars), 'reference_words': len(reference_words), 'char_sub': char_sub, 'char_del': char_del, 'char_ins': char_ins, 'cer': f'{cer:.4f}', 'word_sub': word_sub, 'word_del': word_del, 'word_ins': word_ins, 'wer': f'{wer:.4f}'})
        totals['chars'] += len(reference_chars)
        totals['words'] += len(reference_words)
        totals['char_sub'] += char_sub
        totals['char_del'] += char_del
        totals['char_ins'] += char_ins
        totals['word_sub'] += word_sub
        totals['word_del'] += word_del
        totals['word_ins'] += word_ins
        print(f'[{index}/{len(ocr_files)}] {name}: CER {cer:.2%} (S {char_sub}, D {char_del}, I {char_ins}) | WER {wer:.2%} (S {word_sub}, D {word_del}, I {word_ins})')
    if not rows:
        print('No valid reference.')
        return 1
    overall_cer = (totals['char_sub'] + totals['char_del'] + totals['char_ins']) / totals['chars']
    overall_wer = (totals['word_sub'] + totals['word_del'] + totals['word_ins']) / totals['words']
    OUTPUT.mkdir(parents=True, exist_ok=True)
    results = OUTPUT / 'results.tsv'
    with results.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, delimiter='\t', fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        writer.writerow({'image': 'TOTAL', 'reference_chars': totals['chars'], 'reference_words': totals['words'], 'char_sub': totals['char_sub'], 'char_del': totals['char_del'], 'char_ins': totals['char_ins'], 'cer': f'{overall_cer:.4f}', 'word_sub': totals['word_sub'], 'word_del': totals['word_del'], 'word_ins': totals['word_ins'], 'wer': f'{overall_wer:.4f}'})
    print(f'TOTAL: CER {overall_cer:.2%} | WER {overall_wer:.2%}')
    print(f'Results: {results}')
    return 0
if __name__ == '__main__':
    raise SystemExit(main())

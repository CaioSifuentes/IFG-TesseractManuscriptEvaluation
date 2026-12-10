from pathlib import Path
import cv2
ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'data' / 'inputs'
OUTPUT = ROOT / 'output' / '1_processed'
EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff', '.webp'}
BORDER = 12
LEFT = 0.04
RIGHT = 0.0
TOP = 0.01
BOTTOM = 0.02

def crop_margins(gray):
    height, width = gray.shape
    return gray[int(height * TOP):int(height * (1 - BOTTOM)), int(width * LEFT):int(width * (1 - RIGHT))]

def add_border(gray, size=BORDER):
    return cv2.copyMakeBorder(gray, size, size, size, size, cv2.BORDER_CONSTANT, value=255)

def process(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return add_border(crop_margins(gray))

def main():
    images = sorted((path for path in INPUT.rglob('*') if path.suffix.lower() in EXTENSIONS))
    for path in images:
        relative = path.relative_to(INPUT)
        output = OUTPUT / relative.parent / f'{relative.stem}_gray.png'
        output.parent.mkdir(parents=True, exist_ok=True)
        image = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if image is None:
            print(f'could not read {relative}')
            continue
        cv2.imwrite(str(output), process(image))
        print(f'{relative} -> {output.relative_to(ROOT)}')
    print(f'{len(images)} image(s) processed.')
if __name__ == '__main__':
    main()

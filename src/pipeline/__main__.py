import sys
from importlib import import_module
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
STAGES = {'1': '1_preprocess', '2': '2_tesseract', '3': '3_evaluate'}
for stage in sys.argv[1:] or ['1', '2', '3']:
    name = STAGES.get(stage)
    if name is None:
        raise SystemExit('Usage: python -m pipeline [1|2|3]')
    import_module(name).main()

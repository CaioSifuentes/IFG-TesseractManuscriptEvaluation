# IFG-TesseractManuscriptEvaluation

## Modelo Tesseract

O modelo `por` do `tessdata_best` não é versionado. Baixe-o com:

```powershell
cd src
..\.venv\Scripts\python -m tools.setup_tessdata
```

Alternativa manual: baixe
`https://github.com/tesseract-ocr/tessdata_best/raw/main/por.traineddata`
e salve em `src/tessdata_best/por.traineddata`.

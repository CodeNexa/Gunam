# Daddy's Home - PDF to Excel Converter

Convert huge PDFs (bank records, statements, etc.) into single Excel sheets with **Camelot** for accuracy.

## Features
- Web app (Flask)
- Handles large PDFs page by page
- Tries Camelot first (structured tables), falls back to OCR/text
- Encouraging UI theme

## Usage
```bash
chmod +x run_app.sh
./run_app.sh
```
Open http://0.0.0.0:5000 in your browser.

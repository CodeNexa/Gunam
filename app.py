import os
import threading
import uuid
import camelot
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
import pandas as pd
from flask import Flask, request, render_template, send_file, redirect, url_for
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'pdf'}
tasks = {}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_pdf(task_id, filepath, output_path):
    try:
        # Try Camelot first
        tables = camelot.read_pdf(filepath, pages="all", flavor="stream")
        if tables and len(tables) > 0:
            df_all = pd.concat([t.df for t in tables], ignore_index=True)
        else:
            # Fallback to pdfplumber + OCR
            all_text = []
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        images = convert_from_path(filepath)
                        for img in images:
                            text += pytesseract.image_to_string(img)
                    all_text.append([text])
            df_all = pd.DataFrame(all_text, columns=["Text"])
        
        df_all.to_excel(output_path, index=False, engine="openpyxl")
        tasks[task_id]['status'] = 'done'
        tasks[task_id]['result'] = output_path
    except Exception as e:
        tasks[task_id]['status'] = f'error: {str(e)}'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            task_id = str(uuid.uuid4())
            output_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{task_id}.xlsx")
            tasks[task_id] = {'status': 'processing', 'result': None}
            threading.Thread(target=process_pdf, args=(task_id, filepath, output_path)).start()
            return redirect(url_for('status', task_id=task_id))
    return render_template('index.html')

@app.route('/status/<task_id>')
def status(task_id):
    task = tasks.get(task_id)
    if not task:
        return "Invalid Task ID"
    if task['status'] == 'done':
        return redirect(url_for('download_file', task_id=task_id))
    return render_template('status.html', status=task['status'])

@app.route('/download/<task_id>')
def download_file(task_id):
    task = tasks.get(task_id)
    if task and task['status'] == 'done':
        return send_file(task['result'], as_attachment=True)
    return "Not ready yet."

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=True)

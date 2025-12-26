import os
import subprocess
from flask import Flask, request, send_file
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Configure upload folder
UPLOAD_FOLDER = '/tmp'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return """
    <h1>Pandoc Converter</h1>
    <p>POST a markdown file to <code>/convert</code> with form-data <code>file</code> and <code>output_format</code> (pdf or docx).</p>
    <form action="/convert" method="post" enctype="multipart/form-data">
        <input type="file" name="file">
        <select name="output_format">
            <option value="pdf">PDF</option>
            <option value="docx">Word (DOCX)</option>
        </select>
        <input type="submit" value="Convert">
    </form>
    """

@app.route('/convert', methods=['POST'])
def convert_file():
    if 'file' not in request.files:
        return 'No file part', 400
    
    file = request.files['file']
    output_format = request.form.get('output_format', 'pdf')
    
    if file.filename == '':
        return 'No selected file', 400

    if file:
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Determine output filename
        base_name = os.path.splitext(filename)[0]
        output_filename = f"{base_name}.{output_format}"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

        # Save uploaded file
        file.save(input_path)

        # Build Pandoc command
        # -s: standalone (complete file)
        # --pdf-engine=xelatex: handles fonts better usually
        cmd = ['pandoc', input_path, '-o', output_path, '-s']
        
        if output_format == 'pdf':
            cmd.extend(['--pdf-engine=xelatex'])
        
        try:
            subprocess.run(cmd, check=True)
            return send_file(output_path, as_attachment=True)
        except subprocess.CalledProcessError as e:
            return f"Conversion failed: {str(e)}", 500

if __name__ == '__main__':
    # Render provides the PORT environment variable
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

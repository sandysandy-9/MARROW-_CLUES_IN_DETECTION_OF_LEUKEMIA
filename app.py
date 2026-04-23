import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # 3 = FATAL only
import logging
logging.getLogger('tensorflow').setLevel(logging.ERROR)
logging.getLogger('absl').setLevel(logging.ERROR)

# Setup logging to file
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("startup.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
import numpy as np
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from tensorflow.keras.preprocessing.image import load_img, img_to_array
from tensorflow.keras.applications.resnet50 import preprocess_input
from tensorflow.keras.models import load_model
from sklearn.preprocessing import LabelEncoder
from utils.gradcam import get_last_conv_layer_name, make_gradcam_heatmap, save_and_display_gradcam
from utils.segmentation import count_cells_watershed

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['OUTPUT_FOLDER'] = 'static/output'
app.config['DATABASE'] = 'database.db'


model = load_model('model/mymodel2.h5')

class_labels = ['Benign', 'Pre', 'Pro', 'Early']


label_encoder = LabelEncoder()
label_encoder.fit(class_labels)  


os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
for category in class_labels:
    os.makedirs(os.path.join(app.config['OUTPUT_FOLDER'], category), exist_ok=True)

# ── DB Migration: add confidence column if missing ──
with sqlite3.connect(app.config['DATABASE']) as _db:
    try:
        _db.execute("ALTER TABLE history ADD COLUMN confidence REAL DEFAULT 0.0")
        _db.commit()
    except sqlite3.OperationalError:
        pass  # Column already exists

def connect_db():
    return sqlite3.connect(app.config['DATABASE'])


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        with connect_db() as db:
            cursor = db.cursor()
            try:
                cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
                db.commit()
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('index'))
            except sqlite3.IntegrityError:
                flash('Username already exists.', 'danger')
    return render_template('register.html')


@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    with connect_db() as db:
        cursor = db.cursor()
        cursor.execute('SELECT id, password FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'danger')
            return redirect(url_for('index'))


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html', username=session['username'])


@app.route('/upload', methods=['POST'])
def upload():
    if 'user_id' not in session:
        flash("Please log in first", "danger")
        return redirect(url_for('index'))

    if 'file' not in request.files:
        flash('No file part', 'danger')
        return redirect(url_for('dashboard'))
    
    file = request.files['file']
    if file.filename == '':
        flash('No selected file', 'danger')
        return redirect(url_for('dashboard'))
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            
            img = load_img(filepath, target_size=(224, 224))
            img_array = img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array = preprocess_input(img_array) 

           
            # Get probabilities
            prediction = model.predict(img_array)
            predicted_class = np.argmax(prediction)
            predicted_label = label_encoder.inverse_transform([predicted_class])[0]

            # Store probabilities for XAI
            classes = label_encoder.classes_
            probs = {cls: float(prediction[0][i]) for i, cls in enumerate(classes)}
            session['latest_probs'] = probs
            
            print(f"Probabilities: {probs}")
            print(f"Predicted label: {predicted_label}")
            
            
            max_conf = float(np.max(prediction[0])) * 100

            with connect_db() as db:
                cursor = db.cursor()
                cursor.execute('INSERT INTO history (user_id, filename, prediction, timestamp, confidence) VALUES (?, ?, ?, ?, ?)',
                               (session['user_id'], filename, predicted_label, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), max_conf))
                db.commit()

            # Explainable AI: Generate Heatmap
            try:
                last_conv_layer_name = get_last_conv_layer_name(model)
                heatmap = make_gradcam_heatmap(img_array, model, last_conv_layer_name)
                
                heatmap_filename = f"heatmap_{filename}"
                heatmap_path = os.path.join(app.config['OUTPUT_FOLDER'], heatmap_filename)
                
                save_and_display_gradcam(filepath, heatmap, heatmap_path)
            except Exception as e:
                print(f"Grad-CAM error: {e}")
                heatmap_filename = None

            # Phase 2: Cell Segmentation & Counting
            try:
                cell_count, segmented_filename = count_cells_watershed(filepath, app.config['OUTPUT_FOLDER'])
            except Exception as e:
                print(f"Segmentation error: {e}")
                cell_count = "N/A"
                segmented_filename = None

            flash(f'Prediction: {predicted_label}', 'success')
            # Use 303 to ensure browser switches to GET
            return redirect(url_for('result', 
                                    filename=filename, 
                                    prediction=predicted_label, 
                                    heatmap_filename=str(heatmap_filename), 
                                    cell_count=str(cell_count), 
                                    segmented_filename=str(segmented_filename)), code=303)
        except Exception as e:
            flash(f"Error processing the image: {str(e)}", 'danger')
            return redirect(url_for('dashboard'))


@app.route('/correct_prediction', methods=['POST'])
def correct_prediction():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    filename = request.form['filename']
    corrected_label = request.form['corrected_label']
    
    with connect_db() as db:
        cursor = db.cursor()
        cursor.execute("UPDATE history SET corrected_label = ? WHERE user_id = ? AND filename = ?", 
                       (corrected_label, session['user_id'], filename))
        db.commit()
    
    flash(f"Thank you! Your feedback ({corrected_label}) has been recorded.", "success")
    # Use 303 Redirect for correct PRG (Post-Redirect-Get) pattern
    return redirect(url_for('history'), code=303)


@app.route('/result')
def result():
    filename = request.args.get('filename')
    prediction = request.args.get('prediction')
    heatmap_filename = request.args.get('heatmap_filename')
    cell_count = request.args.get('cell_count')
    segmented_filename = request.args.get('segmented_filename')

    if not filename or not prediction:
        flash("Invalid result request.", 'danger')
        return redirect(url_for('dashboard'))
    
    probs = session.get('latest_probs', {})
    
    return render_template('result.html', filename=filename, prediction=prediction, 
                           heatmap_filename=heatmap_filename, cell_count=cell_count, 
                           segmented_filename=segmented_filename, probs=probs)


@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('index'))

    with connect_db() as db:
        cursor = db.cursor()
        cursor.execute("SELECT id, filename, prediction, timestamp, corrected_label, confidence FROM history WHERE user_id = ? ORDER BY timestamp DESC", (session['user_id'],))
        history_records = cursor.fetchall()

    # Analytics Logic
    stats = {'Benign': 0, 'Pre': 0, 'Pro': 0, 'Early': 0}
    for record in history_records:
        pred = record[2]  # index 2 = prediction (after id, filename)
        if pred in stats:
            stats[pred] += 1
            
    return render_template('history.html', history=history_records, stats=stats)


@app.route('/augmentation')
def augmentation():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    # List images in static/augmented
    aug_dir = os.path.join(app.config['OUTPUT_FOLDER'], '../augmented')
    if os.path.exists(aug_dir):
        images = [f for f in os.listdir(aug_dir) if f.endswith('.png')]
    else:
        images = []
    
    return render_template('augmentation.html', images=images)

@app.route('/run_augmentation', methods=['POST'])
def run_augmentation():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    # Run training for 1 epoch as a demo
    # In production, this would be an async task
    try:
        # We need to reload/recreate models to avoid graph conflicts or just run a subprocess
        # Running as subprocess is safer for memory
        import subprocess
        
        # Log training output to a file for user to see progress
        with open("gan_training.log", "w") as log_file:
            subprocess.Popen(["python", "train_gan.py"], stdout=log_file, stderr=log_file) 
            
        flash("GAN Training started! Check 'gan_training.log' for details.", "success")
    except Exception as e:
        flash(f"Error starting GAN: {e}", "danger")
    
    # Use 303 Redirect for correct PRG (Post-Redirect-Get) pattern
    return redirect(url_for('augmentation'), code=303)


@app.route('/delete_history/<int:entry_id>', methods=['POST'])
def delete_history(entry_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))
    with connect_db() as db:
        cursor = db.cursor()
        cursor.execute("DELETE FROM history WHERE id = ? AND user_id = ?", (entry_id, session['user_id']))
        db.commit()
    flash("Record deleted.", "success")
    return redirect(url_for('history'), code=303)


@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    with connect_db() as db:
        cursor = db.cursor()
        cursor.execute("SELECT filename, prediction, timestamp, corrected_label, confidence FROM history WHERE user_id = ? ORDER BY timestamp ASC", (session['user_id'],))
        records = cursor.fetchall()
    total = len(records)
    stats = {'Benign': 0, 'Pre': 0, 'Pro': 0, 'Early': 0}
    for r in records:
        if r[1] in stats:
            stats[r[1]] += 1
    most_common = max(stats, key=stats.get) if total > 0 else 'N/A'
    member_since = records[0][2].split(' ')[0] if records else 'N/A'
    avg_conf = round(sum((r[4] or 0) for r in records) / total, 1) if total > 0 else 0
    recent = list(reversed(records[-5:])) if records else []
    return render_template('profile.html',
        username=session['username'], total=total, stats=stats,
        most_common=most_common, member_since=member_since,
        avg_conf=avg_conf, recent=recent)


@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return redirect(url_for('index'))

    new_username   = request.form.get('new_username', '').strip()
    current_pw     = request.form.get('current_password', '')
    new_pw         = request.form.get('new_password', '').strip()
    confirm_pw     = request.form.get('confirm_password', '').strip()

    with connect_db() as db:
        cursor = db.cursor()
        cursor.execute('SELECT id, password FROM users WHERE id = ?', (session['user_id'],))
        user = cursor.fetchone()

    if not user or not check_password_hash(user[1], current_pw):
        flash('Current password is incorrect.', 'danger')
        return redirect(url_for('profile'))

    updates = []
    params  = []

    if new_username and new_username != session['username']:
        updates.append('username = ?')
        params.append(new_username)

    if new_pw:
        if new_pw != confirm_pw:
            flash('New passwords do not match.', 'danger')
            return redirect(url_for('profile'))
        if len(new_pw) < 6:
            flash('New password must be at least 6 characters.', 'danger')
            return redirect(url_for('profile'))
        updates.append('password = ?')
        params.append(generate_password_hash(new_pw))

    if not updates:
        flash('No changes were made.', 'info')
        return redirect(url_for('profile'))

    params.append(session['user_id'])
    with connect_db() as db:
        cursor = db.cursor()
        try:
            cursor.execute(f"UPDATE users SET {', '.join(updates)} WHERE id = ?", params)
            db.commit()
            if new_username and new_username != session['username']:
                session['username'] = new_username
            flash('Profile updated successfully! ✅', 'success')
        except sqlite3.IntegrityError:
            flash('That username is already taken.', 'danger')

    return redirect(url_for('profile'))


@app.route('/about')
def about():
    return render_template('about.html')


from flask import send_file

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

@app.route('/download_pdf')
def download_pdf():
    if 'user_id' not in session:
        flash("Please log in first", "danger")
        return redirect(url_for('index'))

    # Fetch Data
    with connect_db() as db:
        cursor = db.cursor()
        cursor.execute("SELECT filename, prediction, timestamp, corrected_label FROM history WHERE user_id = ?", (session['user_id'],))
        history_records = cursor.fetchall()

    pdf_filename = f"MarrowFind_Report_{session['username']}.pdf"
    pdf_path = os.path.join(app.config['OUTPUT_FOLDER'], pdf_filename)
    
    # Setup PDF
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    normal_style = styles['Normal']
    
    # Header
    elements.append(Paragraph("Marrow-Find Medical Report", title_style))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Patient/User: {session['username']}", normal_style))
    elements.append(Paragraph(f"Date Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
    elements.append(Spacer(1, 24))

    # QR Code Generation
    try:
        import qrcode
        # Link to the hosted app (or localhost for demo)
        qr_data = f"http://localhost:5000/history?user={session['username']}"
        qr = qrcode.QRCode(version=1, box_size=5, border=2)
        qr.add_data(qr_data)
        qr.make(fit=True)
        img_qr = qr.make_image(fill='black', back_color='white')
        
        qr_path = os.path.join(app.config['OUTPUT_FOLDER'], f"qr_{session['username']}.png")
        img_qr.save(qr_path)
        
        # Add QR to PDF
        elements.append(Image(qr_path, width=100, height=100))
        elements.append(Paragraph("Scan to view digital history", normal_style))
        elements.append(Spacer(1, 24))
    except ImportError:
        elements.append(Paragraph("(QR Code module not installed)", normal_style))

    # Table Data
    table_data = [['Filename', 'AI Prediction', 'Timestamp', 'Correction']]
    for record in history_records:
        corrected = record[3] if record[3] else "-"
        table_data.append([record[0], record[1], record[2], corrected])

    # Table Style
    table = Table(table_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 24))
    elements.append(Paragraph("Disclaimer: This report is generated by AI (ResNet50) and should be verified by a certified pathologist.", normal_style))

    doc.build(elements)
    
    return send_file(pdf_path, as_attachment=True, download_name=pdf_filename)



@app.route('/chat', methods=['POST'])
def chat():
    """Simple rule-based chatbot endpoint."""
    data = request.get_json()
    msg = data.get('message', '').lower()
    
    if 'benign' in msg:
        reply = "Benign cells are normal, healthy blood cells. They do not indicate cancer."
    elif 'early' in msg:
        reply = "Early Pre-B cells are immature white blood cells. A high count can indicate Acute Lymphoblastic Leukemia (ALL)."
    elif 'pre' in msg:
        reply = "Pre-B cells are a stage in B-cell development. Abnormal accumulation is a sign of leukemia."
    elif 'pro' in msg:
        reply = "Pro-B cells are the earliest stage of B-cell development. They are critical markers in diagnosis."
    elif 'accuracy' in msg or 'reliable' in msg:
        reply = "I am powered by a ResNet50 Deep Learning model trained on the BCCD dataset. My accuracy is approx 94%."
    elif 'hello' in msg or 'hi' in msg:
        reply = "Hello! I am Marrow-AI. Ask me about cell types or your diagnosis."
    else:
        reply = "I'm still learning. Try asking about 'Benign', 'Pre', 'Pro', or 'Early' cells."
        
    return {'reply': reply}


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    import webbrowser
    from threading import Timer
    
    # Silence Werkzeug logs for a cleaner terminal
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)

    def open_browser():
        if not os.environ.get("WERKZEUG_RUN_MAIN"):
            webbrowser.open_new('http://127.0.0.1:5000/')

    print("Starting Marrow-Find Application...")
    print("If browser does not open automatically, visit: http://127.0.0.1:5000/")
    
    Timer(1.5, open_browser).start()
    app.run(debug=True)

import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, send_from_directory, current_app, session

datasets_bp = Blueprint('datasets_bp', __name__)

def get_file_size_formatted(file_path):
    size_bytes = os.path.getsize(file_path)
    if size_bytes >= 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB", size_bytes
    elif size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB", size_bytes
    elif size_bytes >= 1024:
        return f"{size_bytes / 1024:.1f} KB", size_bytes
    return f"{size_bytes} Bytes", size_bytes


# --- Νέο Route για την επιλογή Dataset στο UI ---
@datasets_bp.route('/select_dataset/<path:filename>')
def select_dataset(filename):
    """Αποθηκεύει το όνομα του επιλεγμένου dataset στο Flask session"""
    session['selected_dataset'] = filename
    session.modified = True
    # Επιστροφή στην αρχική σελίδα (Overview) για να φανεί η επιλογή
    return redirect(url_for('overview_bp.overview'))


@datasets_bp.route('/datasets')
def datasets():
    upload_folder = current_app.config['UPLOAD_FOLDER']
    search_query = request.args.get('search', '').strip().lower()
    sort_query = request.args.get('sort', '')

    datasets_list = []
    
    if os.path.exists(upload_folder):
        for filename in os.listdir(upload_folder):
            file_path = os.path.join(upload_folder, filename)
            if os.path.isfile(file_path) and not filename.startswith('.'):
                timestamp = os.path.getmtime(file_path)
                date_uploaded = datetime.fromtimestamp(timestamp).strftime('%b %d, %Y')
                size_str, size_bytes = get_file_size_formatted(file_path)
                
                ext = os.path.splitext(filename)[1].lower()
                status = "Processed" if ext in ['.csv', '.xlsx', '.json'] else "Raw"
                icon = "csv" if ext == ".csv" else "table_chart" if ext in [".xlsx", ".xls"] else "database" if ext == ".json" else "dataset"

                if search_query:
                    if (search_query not in filename.lower() and 
                        search_query not in status.lower() and 
                        search_query not in date_uploaded.lower()):
                        continue

                datasets_list.append({
                    'name': filename,
                    'date': date_uploaded,
                    'timestamp': timestamp,
                    'size': size_str,
                    'bytes': size_bytes,
                    'status': status,
                    'icon': icon
                })

    if sort_query == 'size_asc':
        datasets_list.sort(key=lambda x: x['bytes'])
    elif sort_query == 'size_desc':
        datasets_list.sort(key=lambda x: x['bytes'], reverse=True)
    elif sort_query == 'date_asc':
        datasets_list.sort(key=lambda x: x['timestamp'])
    elif sort_query == 'date_desc':
        datasets_list.sort(key=lambda x: x['timestamp'], reverse=True)

    return render_template('v2page3.html', datasets=datasets_list, search=search_query, sort=sort_query)

@datasets_bp.route('/upload_dataset', methods=['POST'])
def upload_dataset():
    upload_folder = current_app.config['UPLOAD_FOLDER']
    if 'dataset_file' not in request.files:
        return redirect(url_for('datasets_bp.datasets'))
    
    file = request.files['dataset_file']
    if file.filename == '':
        return redirect(url_for('datasets_bp.datasets'))
    
    if file:
        file_path = os.path.join(upload_folder, file.filename)
        file.save(file_path)
        
    return redirect(url_for('datasets_bp.datasets'))

@datasets_bp.route('/download_dataset/<path:filename>')
def download_dataset(filename):
    upload_folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_folder, filename, as_attachment=True)

@datasets_bp.route('/delete_dataset/<path:filename>')
def delete_dataset(filename):
    upload_folder = current_app.config['UPLOAD_FOLDER']
    file_path = os.path.join(upload_folder, filename)
    
    if os.path.exists(file_path):
        os.remove(file_path)
        
    # Αν το dataset που μόλις διεγράφη ήταν το επιλεγμένο, καθάρισέ το από το session
    if session.get('selected_dataset') == filename:
        session.pop('selected_dataset', None)
        session.modified = True
        
    return redirect(url_for('datasets_bp.datasets'))
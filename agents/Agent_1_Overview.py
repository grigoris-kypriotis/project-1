import os
import requests
from datetime import datetime
from flask import Blueprint, render_template, current_app

overview_bp = Blueprint('overview_bp', __name__)

def get_file_size_formatted(file_path):
    size_bytes = os.path.getsize(file_path)
    if size_bytes >= 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB", size_bytes
    elif size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB", size_bytes
    elif size_bytes >= 1024:
        return f"{size_bytes / 1024:.1f} KB", size_bytes
    return f"{size_bytes} Bytes", size_bytes

@overview_bp.route('/')
def overview():
    upload_folder = current_app.config['UPLOAD_FOLDER']
    datasets_list = []
    has_dataset = False
    
    # 4. Ανάκτηση λίστας αρχείων για το Analysis Workspace
    if os.path.exists(upload_folder):
        for filename in os.listdir(upload_folder):
            file_path = os.path.join(upload_folder, filename)
            if os.path.isfile(file_path) and not filename.startswith('.'):
                has_dataset = True
                timestamp = os.path.getmtime(file_path)
                date_uploaded = datetime.fromtimestamp(timestamp).strftime('%b %d, %Y')
                size_str, _ = get_file_size_formatted(file_path)
                
                datasets_list.append({
                    'name': filename,
                    'date': date_uploaded,
                    'size': size_str
                })
                
    # 1. & 3. Άντληση πραγματικών δεδομένων από το grigoris.com
    external_data = {
        "revenue": "N/A",
        "revenue_trend": "N/A",
        "satisfaction": "N/A",
        "satisfaction_trend": "N/A"
    }
    
    try:
        # Αντικατάστησε το URL με το ακριβές API endpoint που επιστρέφει τα JSON δεδομένα στο grigoris.com
        response = requests.get("https://grigoris.com/api/dashboard_data", timeout=5)
        if response.status_code == 200:
            fetched_data = response.json()
            external_data.update(fetched_data)
    except requests.RequestException:
        # Σε περίπτωση που το URL δεν είναι ενεργό ή αποτύχει η σύνδεση, τα πεδία θα παραμείνουν "N/A"
        pass
            
    return render_template('v2page1.html', 
                           has_dataset=has_dataset, 
                           datasets=datasets_list, 
                           data=external_data)
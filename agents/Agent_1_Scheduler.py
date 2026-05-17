import os
import json
import requests
from apscheduler.schedulers.background import BackgroundScheduler

def fetch_daily_data(upload_folder):
    """Εκτελείται καθημερινά στις 00:00. Αντλεί δεδομένα και τα αποθηκεύει τοπικά."""
    # ΣΗΜΕΙΩΣΗ: Το URL πρέπει να αλλαχθεί σε ενεργό API endpoint, το GitHub URL δεν επιστρέφει JSON data.
    api_url = "https://your-backend-api-url.com/daily-data" 
    
    try:
        response = requests.get(api_url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            file_path = os.path.join(upload_folder, 'daily_data.json')
            with open(file_path, 'w') as f:
                json.dump(data, f)
    except requests.RequestException:
        pass # Εδώ εισάγεται η λογική καταγραφής σφαλμάτων (logging) αν το backend είναι εκτός λειτουργίας

def init_scheduler(app):
    """Αρχικοποιεί και εκκινεί τον χρονοπρογραμματιστή."""
    scheduler = BackgroundScheduler()
    # Ρύθμιση για εκτέλεση κάθε μέρα τα μεσάνυχτα (hour=0, minute=0)
    scheduler.add_job(func=fetch_daily_data, trigger="cron", hour=0, minute=0, args=[app.config['UPLOAD_FOLDER']])
    scheduler.start()
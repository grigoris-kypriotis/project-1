import os
from flask import Flask

# Εισαγωγή των Blueprints (Agents)
from agents.Agent_1_Overview import overview_bp
from agents.Agent_2_Main import analytics_bp
from agents.Agent_3_Datasets import datasets_bp

# Εισαγωγή της συνάρτησης αρχικοποίησης του Scheduler
from agents.Agent_1_Scheduler import init_scheduler

app = Flask(__name__, template_folder='templates')

# Το secret_key είναι απαραίτητο για την κρυπτογράφηση και διαχείριση του αντικειμένου session
app.secret_key = 'precision_analytical_system_secret_key'

# Καθορισμός απόλυτης διαδρομής για τον φάκελο δεδομένων και δημιουργία του (εάν δεν υφίσταται)
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Αρχικοποίηση και εκκίνηση του συστήματος background tasks (cron jobs)
init_scheduler(app)

# Καταχώρηση (Registration) των routes της εφαρμογής
app.register_blueprint(overview_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(datasets_bp)

if __name__ == '__main__':
    # Εκτέλεση του τοπικού διακομιστή (development server)
    app.run(debug=True)
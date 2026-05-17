import sys
import os
import traceback
from flask import Blueprint, render_template, session, redirect, url_for, request

# Ορισμός της βασικής διαδρομής της αποσυμπίεσης
base_backend_path = r"C:\Users\grigo\OneDrive\Υπολογιστής\project-1\projecthackathon-main"

# Αυτόματη ανίχνευση της ακριβούς τοποθεσίας του αρχείου orchestrator.py
if os.path.exists(os.path.join(base_backend_path, "orchestrator.py")):
    backend_path = base_backend_path
else:
    backend_path = os.path.join(base_backend_path, "projecthackathon-main")

# Προσθήκη της έγκυρης διαδρομής στο sys.path της Python
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

# Μεταβλητή καταγραφής τεχνικών σφαλμάτων αρχικοποίησης
backend_error_msg = ""

try:
    from orchestrator import Orchestrator
    orchestrator_instance = Orchestrator(write_log=False)
except Exception as e:
    # Καταγραφή του πλήρους traceback σε περίπτωση αποτυχίας
    backend_error_msg = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
    print(f"\n[ΣΦΑΛΜΑ BACKEND] Δεν ήταν δυνατή η φόρτωση του Orchestrator:")
    print(backend_error_msg)
    orchestrator_instance = None

from agents.Agent_2_1_Chat import process_chat_message

analytics_bp = Blueprint('analytics_bp', __name__)

@analytics_bp.route('/analytics')
def analytics():
    if not session.get('chat_history'):
        return redirect(url_for('overview_bp.overview'))
    
    chat_history = session.get('chat_history', [])
    latest_response = session.get('latest_response', None)
    
    return render_template('v2page2.html', chat_history=chat_history, latest_response=latest_response)


@analytics_bp.route('/chat_reply', methods=['POST'])
def chat_reply():
    user_message = request.form.get('user_message')
    
    if not user_message:
        return redirect(url_for('analytics_bp.analytics'))

    # Εγγραφή του μηνύματος του χρήστη στο ιστορικό
    msg, formatted_history = process_chat_message(user_message)
    
    # Διαχείριση περίπτωσης όπου το backend είναι offline
    if not orchestrator_instance:
        error_content = f"Σύστημα: Αποτυχία αρχικοποίησης Backend.\n\n[Τεχνικές Λεπτομέρειες]:\n{backend_error_msg}"
        session['chat_history'].append({
            'role': 'model',
            'content': error_content
        })
        session['latest_response'] = {
            "error": f"Backend offline: {backend_error_msg.splitlines()[0] if backend_error_msg else 'Unknown'}", 
            "panels": []
        }
        session.modified = True
        return redirect(url_for('analytics_bp.analytics'))

    try:
        # Εκτέλεση του αλγορίθμου επεξεργασίας φυσικής γλώσσας στο backend
        turn_log = orchestrator_instance.run(msg, history=formatted_history)
        
        response_data = {
            "text": turn_log.explanation,
            "panels": turn_log.panels,
            "error": turn_log.error
        }
        
        session['chat_history'].append({
            'role': 'model',
            'content': turn_log.explanation or turn_log.error or "Το ερώτημα ολοκληρώθηκε."
        })
        session['latest_response'] = response_data
        
    except Exception as e:
        session['chat_history'].append({
            'role': 'model',
            'content': f"Προέκυψε σφάλμα κατά την εκτέλεση: {str(e)}"
        })
        session['latest_response'] = {"error": str(e), "panels": []}
        
    session.modified = True
    return redirect(url_for('analytics_bp.analytics'))

@analytics_bp.route('/clear_chat', methods=['POST'])
def clear_chat():
    # Διαγραφή του ιστορικού συνομιλίας και της τελευταίας απόκρισης από τη μνήμη session
    session.pop('chat_history', None)
    session.pop('latest_response', None)
    session.modified = True
    
    # Ανακατεύθυνση στην αρχική σελίδα
    return redirect(url_for('overview_bp.overview'))
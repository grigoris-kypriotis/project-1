from flask import session

def process_chat_message(user_message):
    """
    Δέχεται το μήνυμα του χρήστη και ενημερώνει το ιστορικό της συνεδρίας (session).
    Επιστρέφει το τρέχον μήνυμα και το μορφοποιημένο ιστορικό για τον Orchestrator.
    """
    # Αρχικοποίηση του ιστορικού εάν δεν υφίσταται ήδη
    if 'chat_history' not in session:
        session['chat_history'] = []

    # Μορφοποίηση του υπάρχοντος ιστορικού για συμβατότητα με τον Orchestrator.
    # Ο Orchestrator αναμένει λίστα με λεξικά της μορφής: {"role": "user" ή "model", "text": "..."}
    orchestrator_history = []
    for msg in session['chat_history']:
        # Μετατροπή του κλειδιού 'content' σε 'text' για την εξασφάλιση συμβατότητας
        orchestrator_history.append({
            'role': msg['role'],
            'text': msg['content']
        })

    # Καταχώρηση του νέου μηνύματος του χρήστη στο ιστορικό του Flask session
    session['chat_history'].append({
        'role': 'user',
        'content': user_message
    })
    
    # Σήμανση του αντικειμένου session ως τροποποιημένου για την αποθήκευση της κατάστασης
    session.modified = True

    return user_message, orchestrator_history
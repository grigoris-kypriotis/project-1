from flask import session

def process_chat_message(user_message):
    """Δέχεται το μήνυμα, ενημερώνει το session και επιστρέφει το ιστορικό."""
    if 'chat_history' not in session:
        session['chat_history'] = []
    
    # Προσθήκη μηνύματος χρήστη
    session['chat_history'].append({'role': 'user', 'content': user_message})
    
    # Το σύστημα τροποποιείται ώστε να αναμένει απάντηση από το backend. 
    # Προς το παρόν, προσθέτει ένα στατικό μήνυμα.
    session['chat_history'].append({'role': 'system', 'content': 'Processing request via backend...'})
    
    session.modified = True
    return session['chat_history']
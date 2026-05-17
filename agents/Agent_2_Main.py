from flask import Blueprint, render_template, session, redirect, url_for, request
from agents.Agent_2_1_Chat import process_chat_message
from agents.Agent_2_2_Chart import fetch_chart_data
from agents.Agent_2_3_Analysis import fetch_analysis_text

analytics_bp = Blueprint('analytics_bp', __name__)

@analytics_bp.route('/analytics')
def analytics():
    # Επιβολή κλειδώματος σε επίπεδο διακομιστή (Server-side redirect)
    if not session.get('chat_history'):
        return redirect(url_for('overview_bp.overview'))
    
    chat_history = session.get('chat_history', [])
    
    # Σε παραγωγικό περιβάλλον, οι κλήσεις στα Agents 2_2 και 2_3 εκτελούνται εδώ
    # chart_data = fetch_chart_data(chat_history)
    # analysis_text = fetch_analysis_text(chart_data, chat_history)
    
    return render_template('v2page2.html', chat_history=chat_history)

@analytics_bp.route('/chat_reply', methods=['POST'])
def chat_reply():
    """Δέχεται την υποβολή της φόρμας από το UI και προωθεί το string στο Agent 2_1."""
    user_message = request.form.get('user_message')
    if user_message:
        process_chat_message(user_message)
    return redirect(url_for('analytics_bp.analytics'))
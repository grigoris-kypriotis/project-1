import requests

def fetch_analysis_text(chart_data, chat_context):
    """Λαμβάνει τα δεδομένα γραφήματος και ανακτά την ανάλυση κειμένου από το backend."""
    api_url = "https://your-backend-api-url.com/analyze-chart"
    payload = {
        "chart_data": chart_data,
        "context": chat_context
    }
    
    try:
        response = requests.post(api_url, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json().get("analysis_text", "No analysis provided.")
        return "Backend processing error."
    except requests.RequestException:
        return "Failed to establish connection for analysis."
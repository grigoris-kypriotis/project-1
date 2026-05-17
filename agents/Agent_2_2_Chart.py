import requests

def fetch_chart_data(chat_context):
    """Αποστέλλει το ιστορικό στο backend και ανακτά αριθμητικά δεδομένα γραφήματος."""
    api_url = "https://your-backend-api-url.com/generate-chart"
    payload = {"context": chat_context}
    
    try:
        response = requests.post(api_url, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json() # Αναμένει π.χ. {"points": [[0,90], [20,70]]}
        return {"error": "Failed to fetch chart data", "status": response.status_code}
    except requests.RequestException as e:
        return {"error": str(e)}
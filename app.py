from flask import Flask, jsonify, render_template_string
import os
from datetime import datetime

app = Flask(__name__)

# HTML template for the home page
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Demo Python App</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }
        .info {
            margin: 20px 0;
            padding: 15px;
            background-color: #e8f5e9;
            border-left: 4px solid #4CAF50;
            border-radius: 4px;
        }
        .endpoint {
            margin: 10px 0;
            padding: 10px;
            background-color: #f0f0f0;
            border-radius: 4px;
            font-family: monospace;
        }
        a {
            color: #4CAF50;
            text-decoration: none;
        }
        a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🐍 Demo Python Application</h1>
        <div class="info">
            <p><strong>Status:</strong> Running successfully! 🚀</p>
            <p><strong>Container:</strong> {{ container_status }}</p>
            <p><strong>Current Time:</strong> {{ current_time }}</p>
        </div>
        <h2>Available Endpoints:</h2>
        <div class="endpoint">
            <strong>GET /</strong> - This page
        </div>
        <div class="endpoint">
            <strong>GET /api/health</strong> - <a href="/api/health">Health check endpoint</a>
        </div>
        <div class="endpoint">
            <strong>GET /api/info</strong> - <a href="/api/info">Application information</a>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    """Home page with application information"""
    container_status = "Running in Docker" if os.path.exists('/.dockerenv') else "Running locally"
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return render_template_string(HTML_TEMPLATE, 
                                 container_status=container_status,
                                 current_time=current_time)

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'demo-python-app'
    })

@app.route('/api/info')
def info():
    """Application information endpoint"""
    return jsonify({
        'app_name': 'Demo Python Application',
        'version': '1.0.0',
        'python_version': os.sys.version,
        'environment': 'docker' if os.path.exists('/.dockerenv') else 'local',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)

# Made with Bob

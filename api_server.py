# api_server.py - Save this on your Desktop
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Store the latest data
latest_data = {
    "temperature": "Waiting...",
    "vibration": "Waiting...",
    "speed": "Waiting...",
    "defectRate": "Waiting...",
    "anomaly": {"status": "NORMAL", "score": 0},
    "aiDiagnosis": {"text": "Click 'Execute Workflow' in n8n to get AI diagnosis"}
}

# HTML Dashboard
DASHBOARD_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>AI Factory Monitor</title>
    <style>
        body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 20px; background: #0a0e27; color: white; }
        .container { max-width: 1400px; margin: auto; }
        h1 { color: #e94560; text-align: center; }
        .subtitle { text-align: center; color: #888; margin-bottom: 30px; }
        .metrics { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-bottom: 30px; }
        .metric-card { background: #16213e; border-radius: 15px; padding: 20px; text-align: center; }
        .metric-value { font-size: 36px; font-weight: bold; margin: 10px 0; }
        .metric-label { color: #888; }
        .warning-card { background: #1a1a0a; border-left: 5px solid #ffd700; border-radius: 10px; padding: 20px; margin-bottom: 20px; }
        .normal-card { background: #0a1a0a; border-left: 5px solid #00ff88; border-radius: 10px; padding: 20px; }
        .critical-card { background: #1a0a0a; border-left: 5px solid #ff0000; border-radius: 10px; padding: 20px; }
        .ai-box {
            background: linear-gradient(135deg, #123b6e, #1b4f8a);
            border-radius: 16px;
            padding: 16px;
            margin-top: 15px;
            border: 1px solid rgba(255, 255, 255, 0.15);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
        }
        .badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 12px; }
        .badge-warning { background: #ffd700; color: #000; }
        .badge-normal { background: #00ff88; color: #000; }
        .badge-critical { background: #ff0000; }
        pre { white-space: pre-wrap; font-family: inherit; }
        .status-bar { background: #16213e; padding: 10px; border-radius: 10px; text-align: center; margin-bottom: 20px; }
        .last-update { color: #888; font-size: 12px; text-align: center; margin-top: 20px; }
        .health-row { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; margin-bottom: 12px; }
        .soft-chip {
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 999px;
            padding: 6px 12px;
            font-size: 12px;
        }
        .ai-title { font-size: 24px; font-weight: 700; letter-spacing: 0.3px; margin: 0 0 10px 0; }
        .ai-note { font-size: 13px; color: #d5e6ff; opacity: 0.9; margin-bottom: 10px; }
        .diagnosis-text {
            background: rgba(4, 21, 43, 0.45);
            border-radius: 12px;
            padding: 14px;
            border: 1px solid rgba(255, 255, 255, 0.12);
            line-height: 1.45;
        }
        .insight-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
            margin-top: 10px;
        }
        .insight-card {
            background: rgba(7, 20, 42, 0.55);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 12px;
            padding: 12px;
        }
        .card-kicker {
            color: #97c6ff;
            font-size: 12px;
            letter-spacing: 0.4px;
            text-transform: uppercase;
            margin-bottom: 6px;
        }
        .card-content { margin: 0; color: #ecf5ff; line-height: 1.45; font-size: 15px; }
        .list-clean { margin: 0; padding-left: 18px; color: #ecf5ff; line-height: 1.45; }
        .list-clean li { margin-bottom: 6px; }
        details.ai-raw {
            margin-top: 12px;
            background: rgba(6, 18, 36, 0.45);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 10px;
            padding: 10px 12px;
        }
        details.ai-raw summary { cursor: pointer; color: #c4deff; }
        .raw-text {
            margin-top: 10px;
            white-space: pre-wrap;
            font-family: Consolas, monospace;
            font-size: 12px;
            color: #e0edff;
        }
        @media (max-width: 900px) {
            .metrics { grid-template-columns: repeat(2, 1fr); }
            .insight-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏭 AI Process Sentinel</h1>
        <div class="subtitle">Real-Time Factory Monitoring with AI Diagnosis</div>
        
        <div class="status-bar">
            📡 Status: <span id="status">Connected</span>
            <span style="margin-left: 20px;">🔄 Auto-refresh every 3 seconds</span>
        </div>
        
        <div id="content">
            <div style="text-align: center; padding: 50px;">Loading data...</div>
        </div>
        
        <div class="last-update" id="lastUpdate"></div>
    </div>

    <script>
        async function fetchData() {
            try {
                const response = await fetch('/api/data');
                const data = await response.json();
                try {
                    displayData(data);
                    document.getElementById('status').textContent = 'Connected';
                } catch (renderError) {
                    console.error('Render error:', renderError);
                    document.getElementById('status').textContent = 'Render error';
                    document.getElementById('content').innerHTML = '<div style="text-align:center; padding:40px; color:#ffb3b3;">Data received but UI rendering failed. Press Ctrl+F5 to reload.</div>';
                }
            } catch (error) {
                console.error('Error:', error);
                document.getElementById('status').textContent = 'Disconnected';
                document.getElementById('content').innerHTML = '<div style="text-align:center; padding:40px; color:#ffd2a3;">Unable to fetch data from API.</div>';
            }
        }

        function escapeHtml(value) {
            return String(value || '')
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#039;');
        }

        function parseDiagnosis(text) {
            const lines = String(text || '').split('\\n').map((line) => line.trim()).filter(Boolean);
            const observations = [];
            const actions = [];
            let summary = '';
            let rootCause = '';
            let inActions = false;

            for (const line of lines) {
                const lower = line.toLowerCase();

                if (lower.startsWith('action')) {
                    inActions = true;
                    continue;
                }

                if (lower.startsWith('root cause')) {
                    rootCause = line.split(':').slice(1).join(':').trim() || line;
                    inActions = false;
                    continue;
                }

                if (line.startsWith('*')) {
                    observations.push(line.replace('*', '').trim());
                    continue;
                }

                const startsWithStep = (line.length > 2 && /[0-9]/.test(line[0]) && (line[1] === '.' || line[1] === ')'));
                if (startsWithStep) {
                    actions.push(line.substring(2).trim());
                    continue;
                }

                if (!summary && !lower.includes('anomaly analysis')) {
                    summary = line;
                }

                if (inActions && line.length > 2) {
                    actions.push(line);
                }
            }

            if (!summary) {
                summary = observations[0] || 'The agent produced an analysis for current machine conditions.';
            }
            if (!rootCause) {
                rootCause = 'Root cause is not explicitly identified in this response yet.';
            }
            if (actions.length === 0) {
                actions.push('Continue monitoring and trigger maintenance workflow if warning persists.');
            }

            return { summary, observations, rootCause, actions };
        }
        
        function displayData(data) {
            const anomaly = data.anomaly || { status: 'NORMAL', score: 0 };
            const status = anomaly.status || 'NORMAL';
            const aiDiagnosis = data.aiDiagnosis || {};
            
            let statusClass = 'normal-card';
            let statusBadge = 'badge-normal';
            if (status === 'WARNING') { statusClass = 'warning-card'; statusBadge = 'badge-warning'; }
            if (status === 'CRITICAL') { statusClass = 'critical-card'; statusBadge = 'badge-critical'; }
            const parsed = parseDiagnosis(aiDiagnosis.text || '');
            const observationItems = parsed.observations.length
                ? parsed.observations.map((item) => `<li>${escapeHtml(item)}</li>`).join('')
                : '<li>No notable abnormal signals captured.</li>';
            const actionItems = parsed.actions.map((item) => `<li>${escapeHtml(item)}</li>`).join('');
            
            const html = `
                <div class="metrics">
                    <div class="metric-card"><div class="metric-label">🌡️ TEMPERATURE</div><div class="metric-value">${data.temperature || 'N/A'}°C</div></div>
                    <div class="metric-card"><div class="metric-label">📳 VIBRATION</div><div class="metric-value">${data.vibration || 'N/A'}</div></div>
                    <div class="metric-card"><div class="metric-label">⚙️ SPEED</div><div class="metric-value">${Math.round(data.speed || 0)} RPM</div></div>
                    <div class="metric-card"><div class="metric-label">📉 DEFECT RATE</div><div class="metric-value">${((data.defectRate || 0) * 100).toFixed(1)}%</div></div>
                </div>
                <div class="${statusClass}">
                    <div class="health-row">
                        <span class="badge ${statusBadge}">${status}</span>
                        <span class="soft-chip">Anomaly Score: ${Number(anomaly.score || 0).toFixed(2)}</span>
                        <span class="soft-chip">Machine Mood: ${status === 'CRITICAL' ? 'Needs Help' : status === 'WARNING' ? 'Watch Closely' : 'Happy'}</span>
                    </div>
                    ${aiDiagnosis.text ? `
                    <div class="ai-box">
                        <div class="ai-title">🤖 AI Diagnosis</div>
                        <div class="ai-note">Structured brief from your monitoring agent.</div>
                        <div class="insight-grid">
                            <div class="insight-card">
                                <div class="card-kicker">Summary</div>
                                <p class="card-content">${escapeHtml(parsed.summary)}</p>
                            </div>
                            <div class="insight-card">
                                <div class="card-kicker">Root Cause</div>
                                <p class="card-content">${escapeHtml(parsed.rootCause)}</p>
                            </div>
                            <div class="insight-card">
                                <div class="card-kicker">Signals</div>
                                <ul class="list-clean">${observationItems}</ul>
                            </div>
                            <div class="insight-card">
                                <div class="card-kicker">Action Plan</div>
                                <ul class="list-clean">${actionItems}</ul>
                            </div>
                        </div>
                        <details class="ai-raw">
                            <summary>View full model output</summary>
                            <div class="raw-text">${escapeHtml(aiDiagnosis.text)}</div>
                        </details>
                    </div>
                    ` : ''}
                </div>
            `;
            document.getElementById('content').innerHTML = html;
            document.getElementById('lastUpdate').innerHTML = `Last updated: ${new Date().toLocaleString()}`;
        }
        
        fetchData();
        setInterval(fetchData, 3000);
    </script>
</body>
</html>
'''

@app.route('/')
def dashboard():
    return render_template_string(DASHBOARD_HTML)

@app.route('/api/data', methods=['GET', 'POST'])
def handle_data():
    global latest_data
    if request.method == 'POST':
        incoming = request.get_json(silent=True) or {}
        latest_data = incoming
        print(f"📥 Received data from n8n: {latest_data.get('temperature', 'N/A')}°C")
        return jsonify({"status": "ok"})
    else:
        return jsonify(latest_data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
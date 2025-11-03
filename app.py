from flask import Flask, render_template, send_file, request, redirect, url_for
import pandas as pd
import io
import os
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def dashboard():
    df = pd.read_csv('data/inventory.csv')
    df['reorder_needed'] = df['current_stock'] < df['reorder_threshold']
    df['suggested_reorder'] = df['reorder_threshold'] - df['current_stock']
    df['suggested_reorder'] = df['suggested_reorder'].apply(lambda x: max(x, 0))
    parts = df.to_dict(orient='records')

    # Windows-safe timestamp formatting
    mod_time = os.path.getmtime('data/inventory.csv')
    dt = datetime.fromtimestamp(mod_time)
    hour = dt.strftime('%I').lstrip('0') or '0'
    last_updated = dt.strftime(f'%b %d, %Y at {hour}:%M %p')

    return render_template('dashboard.html', parts=parts, last_updated=last_updated)

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    if file and file.filename.endswith('.csv'):
        file.save(os.path.join('data', 'inventory.csv'))
    return redirect(url_for('dashboard'))

@app.route('/download-reorder')
def download_reorder():
    df = pd.read_csv('data/inventory.csv')
    df['suggested_reorder'] = df['reorder_threshold'] - df['current_stock']
    df['suggested_reorder'] = df['suggested_reorder'].apply(lambda x: max(x, 0))
    reorder_df = df[df['current_stock'] < df['reorder_threshold']]
    output = io.StringIO()
    reorder_df.to_csv(output, index=False)
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name='reorder_list.csv'
    )

if __name__ == '__main__':
    app.run(debug=True)
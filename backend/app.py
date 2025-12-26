"""Flask Web Application - Main file"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import uuid
import pandas as pd

from backend.config import Config, allowed_file
from backend.algorithms.id3 import ID3
from backend.algorithms.c45 import C45
from backend.models.step_tracker import StepTracker
from backend.utils.data_processor import load_csv, validate_data, get_data_info, preprocess_data, detect_and_remove_id_columns
from backend.utils.tree_serializer import serialize_tree, serialize_steps, calculate_tree_metrics

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.config.from_object(Config)
CORS(app)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


@app.route('/')
def index():
    """Main page"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload CSV file"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'File not found'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400

        if file and allowed_file(file.filename):
            session_id = str(uuid.uuid4())
            filename = f"{session_id}.csv"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            data = load_csv(filepath)

            app.config['SESSIONS'][session_id] = {
                'filepath': filepath,
                'data': data,
                'tree': None,
                'steps': None,
                'algorithm': None
            }

            data_info = get_data_info(data)

            return jsonify({
                'success': True,
                'session_id': session_id,
                'data_info': data_info
            }), 200

        return jsonify({'success': False, 'error': 'Invalid file format. Only CSV supported.'}), 400

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/data/preview', methods=['POST'])
def preview_data():
    """Data preview"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')

        if not session_id or session_id not in app.config['SESSIONS']:
            return jsonify({'success': False, 'error': 'Invalid session'}), 400

        session_data = app.config['SESSIONS'][session_id]['data']

        preview = {
            'columns': list(session_data.columns),
            'rows': session_data.head(10).to_dict(orient='records'),
            'total_rows': len(session_data)
        }

        return jsonify({'success': True, 'preview': preview}), 200

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/algorithm/id3', methods=['POST'])
def run_id3():
    """Run ID3 algorithm"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        target_attribute = data.get('target_attribute')
        max_depth = data.get('max_depth', 10)
        min_samples_split = data.get('min_samples_split', 2)

        if not session_id or session_id not in app.config['SESSIONS']:
            return jsonify({'success': False, 'error': 'Invalid session'}), 400

        if not target_attribute:
            return jsonify({'success': False, 'error': 'Target attribute not specified'}), 400

        df = app.config['SESSIONS'][session_id]['data']
        validate_data(df, target_attribute)
        df = preprocess_data(df)

        # ID sutunlarini otomatik cikar
        df, removed_cols = detect_and_remove_id_columns(df, target_attribute)
        if removed_cols:
            print(f"ID columns removed: {removed_cols}", file=sys.stderr, flush=True)

        step_tracker = StepTracker()
        print(f"BEFORE FIT: step_tracker id = {id(step_tracker)}, steps = {len(step_tracker)}", file=sys.stderr, flush=True)
        id3 = ID3(max_depth=max_depth, min_samples_split=min_samples_split, step_tracker=step_tracker)
        print(f"AFTER ID3 INIT: id3.step_tracker id = {id(id3.step_tracker)}, steps = {len(id3.step_tracker)}", file=sys.stderr, flush=True)
        tree = id3.fit(df, target_attribute)
        print(f"AFTER FIT: step_tracker id = {id(step_tracker)}, steps = {len(step_tracker)}", file=sys.stderr, flush=True)
        print(f"AFTER FIT: id3.step_tracker id = {id(id3.step_tracker)}, steps = {len(id3.step_tracker)}", file=sys.stderr, flush=True)

        tree_dict = serialize_tree(tree)
        steps_dict = serialize_steps(step_tracker)
        metrics = calculate_tree_metrics(tree)

        print(f"DEBUG: StepTracker has {len(step_tracker)} steps", file=sys.stderr, flush=True)
        print(f"DEBUG: steps_dict = {steps_dict}", file=sys.stderr, flush=True)
        print(f"DEBUG: Returning {len(steps_dict['steps'])} steps to frontend", file=sys.stderr, flush=True)

        app.config['SESSIONS'][session_id]['tree'] = tree
        app.config['SESSIONS'][session_id]['steps'] = step_tracker
        app.config['SESSIONS'][session_id]['algorithm'] = 'ID3'
        app.config['SESSIONS'][session_id]['model'] = id3

        return jsonify({
            'success': True,
            'session_id': session_id,
            'tree': tree_dict,
            'steps': steps_dict['steps'],
            'metrics': metrics,
            'algorithm': 'ID3'
        }), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/algorithm/c45', methods=['POST'])
def run_c45():
    """Run C4.5 algorithm"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        target_attribute = data.get('target_attribute')
        max_depth = data.get('max_depth', 10)
        min_samples_split = data.get('min_samples_split', 2)

        if not session_id or session_id not in app.config['SESSIONS']:
            return jsonify({'success': False, 'error': 'Invalid session'}), 400

        if not target_attribute:
            return jsonify({'success': False, 'error': 'Target attribute not specified'}), 400

        df = app.config['SESSIONS'][session_id]['data']
        validate_data(df, target_attribute)
        df = preprocess_data(df)

        # ID sutunlarini otomatik cikar
        df, removed_cols = detect_and_remove_id_columns(df, target_attribute)
        if removed_cols:
            print(f"ID columns removed: {removed_cols}", file=sys.stderr, flush=True)

        step_tracker = StepTracker()
        c45 = C45(max_depth=max_depth, min_samples_split=min_samples_split, step_tracker=step_tracker)
        tree = c45.fit(df, target_attribute)

        tree_dict = serialize_tree(tree)
        steps_dict = serialize_steps(step_tracker)
        metrics = calculate_tree_metrics(tree)

        app.config['SESSIONS'][session_id]['tree'] = tree
        app.config['SESSIONS'][session_id]['steps'] = step_tracker
        app.config['SESSIONS'][session_id]['algorithm'] = 'C4.5'
        app.config['SESSIONS'][session_id]['model'] = c45

        return jsonify({
            'success': True,
            'session_id': session_id,
            'tree': tree_dict,
            'steps': steps_dict['steps'],
            'metrics': metrics,
            'algorithm': 'C4.5'
        }), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/results/<session_id>', methods=['GET'])
def get_results(session_id):
    """Get results"""
    try:
        if session_id not in app.config['SESSIONS']:
            return jsonify({'success': False, 'error': 'Invalid session'}), 400

        session_data = app.config['SESSIONS'][session_id]

        if not session_data['tree']:
            return jsonify({'success': False, 'error': 'Algorithm not yet run'}), 400

        tree_dict = serialize_tree(session_data['tree'])
        steps_dict = serialize_steps(session_data['steps'])
        metrics = calculate_tree_metrics(session_data['tree'])

        return jsonify({
            'success': True,
            'tree': tree_dict,
            'steps': steps_dict['steps'],
            'metrics': metrics,
            'algorithm': session_data['algorithm']
        }), 200

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/examples', methods=['GET'])
def get_examples():
    """List example datasets"""
    examples = [
        {'id': 'weather', 'name': 'Weather Dataset', 'description': 'Classic weather dataset'},
        {'id': 'play-tennis', 'name': 'Play Tennis', 'description': 'Tennis play decision'},
        {'id': 'iris', 'name': 'Iris Dataset', 'description': 'Continuous attributes for C4.5'}
    ]
    return jsonify({'success': True, 'examples': examples}), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)

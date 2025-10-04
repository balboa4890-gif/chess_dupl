from flask import Flask, request, jsonify
from oppa.chess import get_game_pgn_from_url

app = Flask(__name__)

@app.route('/download_pgn', methods=['POST'])
def download_pgn():
    data = request.get_json()
    username = data.get('username', '').strip()
    game_url = data.get('gameUrl', '').strip()
    if not username or not game_url:
        return jsonify({'success': False, 'error': 'Username and game URL required.'})
    pgn = get_game_pgn_from_url(game_url, username)
    if pgn:
        return jsonify({'success': True, 'pgn': pgn})
    else:
        return jsonify({'success': False, 'error': 'PGN not found for this game/user.'})

if __name__ == '__main__':
    app.run(debug=True)

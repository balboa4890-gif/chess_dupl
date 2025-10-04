import requests
import re
import json

def get_game_pgn_from_url(url: str, username: str) -> str | None:
    """
    Fetches the PGN of a chess.com game by looking through a player's monthly archives.
    Matches by game ID instead of full URL for reliability.
    """
    print(f"Fetching archives for player: {username}")

    # Extract game ID from the URL
    match = re.search(r'(\d+)$', url)
    if not match:
        print("Error: Could not extract game ID from the URL.")
        return None
    game_id = match.group(1)

    archives_url = f"https://api.chess.com/pub/player/{username}/games/archives"
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (YourAppName/1.0; your-contact-email@example.com)'
        }
        response = requests.get(archives_url, headers=headers)
        response.raise_for_status()
        archives_data = response.json()
        for monthly_archive_url in reversed(archives_data.get('archives', [])):
            print(f"Searching archive: {monthly_archive_url}")
            monthly_games_response = requests.get(monthly_archive_url, headers=headers)
            if not monthly_games_response.ok:
                continue
            monthly_games_data = monthly_games_response.json()
            for game in monthly_games_data.get('games', []):
                # Match by game ID in the URL
                game_url = game.get('url', '')
                game_url_id_match = re.search(r'(\d+)$', game_url)
                if game_url_id_match and game_url_id_match.group(1) == game_id:
                    print("Found game! Extracting PGN.")
                    if 'pgn' in game:
                        return game['pgn']
                    else:
                        print("Error: Game found, but PGN data is missing.")
                        return None
        print("\nError: Game not found in any of the player's archives.")
        print("Please check the username and URL. The game might be too old or from a different account.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from chess.com API: {e}")
        print("This could be due to a network issue, an invalid username, or a change in the chess.com API.")
        return None
    except json.JSONDecodeError:
        print("Error: Failed to decode JSON from the API response.")
        return None

def main():
    """Main function to run the PGN fetcher."""
    print("Chess.com Game PGN Downloader")
    print("="*30)
    
    username = input("Enter the chess.com username of one of the players: ").strip()
    url = input("Paste the chess.com game URL and press Enter: ").strip()
    
    if not url or not username:
        print("Username and URL are required. Exiting.")
        return
        
    pgn_content = get_game_pgn_from_url(url, username)
    
    if pgn_content:
        # Create a filename from the URL
        sanitized_url = re.sub(r'[^a-zA-Z0-9]', '_', url)
        filename = f"game_{sanitized_url[-50:]}.pgn"
        
        try:
            with open(filename, 'w') as f:
                f.write(pgn_content)
            print(f"\nSuccessfully saved PGN to: {filename}")
            print("\nYou can now use this PGN file with a chess engine like Stockfish or a GUI like Lichess Import to analyze the game.")
        except IOError as e:
            print(f"Error writing PGN to file: {e}")

if __name__ == '__main__':
    main()

import requests
import re
import json

def get_game_pgn_from_url(url: str, username: str) -> str | None:
    """
    Fetches the PGN of a chess.com game by looking through a player's monthly archives.
    """
    print(f"Fetching archives for player: {username}")

    # The official API requires fetching monthly archives.
    # We need to find the correct month archive to search.
    # A simple approach is to try recent months, but this is inefficient.
    # A better way is to get the list of all archive URLs first.
    
    archives_url = f"https://api.chess.com/pub/player/{username}/games/archives"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (YourAppName/1.0; your-contact-email@example.com)'
        }
        response = requests.get(archives_url, headers=headers)
        response.raise_for_status()
        archives_data = response.json()
        
        # The response contains a list of monthly archive URLs.
        # We'll search them in reverse (most recent first).
        for monthly_archive_url in reversed(archives_data.get('archives', [])):
            print(f"Searching archive: {monthly_archive_url}")
            monthly_games_response = requests.get(monthly_archive_url, headers=headers)
            if not monthly_games_response.ok:
                continue
                
            monthly_games_data = monthly_games_response.json()
            
            for game in monthly_games_data.get('games', []):
                # Check if the game's URL matches the one we're looking for.
                if game.get('url') == url:
                    print("Found game! Extracting PGN.")
                    if 'pgn' in game:
                        return game['pgn']
                    else:
                        # If PGN isn't in the main object, it might be in a 'pgn' key.
                        # Sometimes the full PGN is provided in a separate property.
                        # This part might need adjustment based on API response structure.
                        # For now, we assume it's top-level in the game object.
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

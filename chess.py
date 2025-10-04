import requests
import re
import json

def get_game_pgn_from_url(url: str) -> str | None:
    """
    Fetches the PGN of a chess.com game from its URL.
    
    This function extracts the game ID from the URL and uses the public
    chess.com API to get the game data, then extracts the PGN.
    """
    print(f"Fetching game from URL: {url}")

    match = re.search(r'/(\d+)$', url)
    if not match:
        print("Error: Could not find a game ID in the URL.")
        print("Please use a URL like 'https://www.chess.com/game/live/123456789'")
        return None
        
    game_id = match.group(1)
    # This is an undocumented but known endpoint. It may break in the future.
    api_url = f"https://www.chess.com/callback/game/{game_id}"

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'
        }
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()  # Raise an exception for bad status codes
        
        game_data = response.json()
        
        if 'pgn' in game_data:
            return game_data['pgn']
        else:
            print("Error: 'pgn' key not found in the API response.")
            print("The API structure might have changed or the game is not available.")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from chess.com API: {e}")
        return None
    except json.JSONDecodeError:
        print("Error: Failed to decode JSON from the API response. The game might not exist or the API is down.")
        return None

def main():
    """Main function to run the PGN fetcher."""
    print("Chess.com Game PGN Downloader")
    print("="*30)
    
    url = input("Paste the chess.com game URL and press Enter: ").strip()
    
    if not url:
        print("No URL provided. Exiting.")
        return
        
    pgn_content = get_game_pgn_from_url(url)
    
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

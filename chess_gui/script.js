document.getElementById('pgnForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    const username = document.getElementById('username').value.trim();
    const gameUrl = document.getElementById('gameUrl').value.trim();
    const resultDiv = document.getElementById('result');
    resultDiv.textContent = '';

    if (!username || !gameUrl) {
        resultDiv.textContent = 'Please enter both username and game URL.';
        return;
    }

    resultDiv.textContent = 'Fetching PGN...';

    // Call the backend API (Flask or FastAPI) to get the PGN
    try {
        const response = await fetch('/download_pgn', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, gameUrl })
        });
        if (!response.ok) {
            resultDiv.textContent = 'Error fetching PGN.';
            return;
        }
        const data = await response.json();
        if (data.success && data.pgn) {
            // Create a download link for the PGN file
            const blob = new Blob([data.pgn], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'game.pgn';
            a.textContent = 'Download PGN';
            resultDiv.innerHTML = '';
            resultDiv.appendChild(a);
        } else {
            resultDiv.textContent = data.error || 'PGN not found.';
        }
    } catch (err) {
        resultDiv.textContent = 'Network error or server not running.';
    }
});

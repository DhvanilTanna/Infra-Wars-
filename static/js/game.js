function startGame(mode) {
    console.log(`Starting game in ${mode} mode.`);

    // Initialize the UI for the selected mode
    initUI(mode);

    // Add loading message
    addIntelligenceMessage('SYSTEM', `Initializing ${mode.toUpperCase()} mode...`, 'system');

    // Notify the server to start the game
    socket.emit('start_game', { mode: mode });

    // Show attack animation for dramatic effect
    setTimeout(() => {
        if (mode !== 'auto') {
            addIntelligenceMessage('SYSTEM', 'Cyber warfare simulation active. Stay vigilant.', 'system');
        }
    }, 1000);
}

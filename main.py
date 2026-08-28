"""
main.py - Entry point for Crafted Depths.

Run this file to start the game:
    python main.py

Execution order:
  1. deps.py runs and installs missing packages (PyQt6)
  2. Logger is set up
  3. PyQt6 app is created
  4. Theme stylesheet applied
  5. GameState is created + save loaded (if any)
  6. MainWindow is shown
  7. App exec loop runs
"""

# Step 1: ensure dependencies BEFORE any third-party imports
import deps
deps.ensure_dependencies()

# Step 2: now safe to import everything else
import sys
from logger import get_logger

log = get_logger("main")
log.info("=== Crafted Depths starting ===")

try:
    from PyQt6.QtWidgets import QApplication

    from theme import get_stylesheet
    from game.game_state import GameState
    from ui.main_window import MainWindow

except ImportError as e:
    print(f"[FATAL] Import error after dependency install: {e}")
    sys.exit(1)


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Crafted Depths")
    app.setStyle("Fusion")  # Fusion base is cleanest on all platforms

    # Apply global stylesheet
    app.setStyleSheet(get_stylesheet())

    # Game state
    gs = GameState()
    loaded = gs.load()
    if loaded:
        log.info("Save data loaded successfully.")
    else:
        log.info("Fresh game started.")

    # Main window
    window = MainWindow(gs)
    window.show()

    log.info("Entering Qt event loop.")
    code = app.exec()
    log.info("Qt event loop exited with code %d.", code)
    sys.exit(code)


if __name__ == "__main__":
    main()

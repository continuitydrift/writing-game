"""
ui/factory.py - UI factory for automatic UI selection

This module provides a factory function that automatically selects
the best available UI implementation:
1. Textual TUI (if installed) - primary choice
2. Simple CLI (always available) - fallback

This allows the game to work out-of-the-box while providing
a better experience when dependencies are installed.
"""

from typing import Optional
from .interface import UIInterface


def create_ui(preferred: Optional[str] = None) -> UIInterface:
    """
    Create and return the appropriate UI instance.
    
    Automatically selects the best available UI based on:
    1. User preference (if specified)
    2. Installed packages (Textual vs CLI)
    
    Args:
        preferred (Optional[str]): Preferred UI type. Options:
            - "textual": Force Textual UI (will raise error if not installed)
            - "cli": Force simple CLI
            - None: Auto-detect best available (default)
    
    Returns:
        UIInterface: An instance of the selected UI implementation
    
    Raises:
        ImportError: If requested UI is not available
        ValueError: If invalid preferred value is provided
    
    Example:
        >>> ui = create_ui()  # Auto-detect
        >>> ui = create_ui("textual")  # Force Textual
        >>> ui = create_ui("cli")  # Force CLI
    """
    
    if preferred is None:
        # Auto-detect: try Textual first, fall back to CLI
        return _auto_detect_ui()
    
    elif preferred == "textual":
        # User explicitly wants Textual
        try:
            from .textual_ui import create_textual_ui
            return create_textual_ui()
        except ImportError as e:
            raise ImportError(
                "Textual UI requested but not installed.\n"
                "Install with: pip install textual\n"
                "Or use preferred='cli' for basic interface"
            ) from e
    
    elif preferred == "cli":
        # User explicitly wants CLI
        from .cli import create_cli
        return create_cli()
    
    else:
        # Invalid option
        raise ValueError(
            f"Unknown UI type: {preferred}\n"
            "Valid options: 'textual', 'cli', or None (auto-detect)"
        )


def _auto_detect_ui() -> UIInterface:
    """
    Automatically detect and create the best available UI.
    
    Detection order:
    1. Try to import and create Textual UI
    2. Fall back to Simple CLI
    
    Returns:
        UIInterface: The best available UI instance
    """
    # Try Textual first (preferred, richer experience)
    try:
        from .textual_ui import TEXTUAL_AVAILABLE, create_textual_ui
        
        if TEXTUAL_AVAILABLE:
            print("Using Textual TUI (rich terminal interface)")
            return create_textual_ui()
    
    except ImportError:
        pass  # Textual not available, continue to CLI
    
    # Fall back to CLI (always works)
    print("Textual not available, using basic CLI")
    from .cli import create_cli
    return create_cli()


def is_textual_available() -> bool:
    """
    Check if Textual is installed and available.
    
    Useful for checking capabilities before starting the game.
    
    Returns:
        bool: True if Textual is available, False otherwise
    """
    try:
        from .textual_ui import TEXTUAL_AVAILABLE
        return TEXTUAL_AVAILABLE
    except ImportError:
        return False


def get_available_uis() -> list:
    """
    Get a list of all available UI types.
    
    Returns:
        list: List of available UI type names (e.g., ["textual", "cli"])
    """
    available = []
    
    if is_textual_available():
        available.append("textual")
    
    # CLI is always available
    available.append("cli")
    
    return available

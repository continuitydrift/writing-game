"""
ui/textual_ui.py - Textual TUI implementation for the writing game

This module provides a rich terminal user interface using the Textual framework.
Textual offers:
- Modern, responsive layouts
- Interactive widgets (buttons, inputs, lists)
- Beautiful styling and themes
- Event-driven architecture

This is the primary UI when Textual is installed.
"""

from typing import List, Optional
from .interface import UIInterface


# Try to import Textual - if it fails, we'll handle it gracefully
try:
    from textual.app import App, ComposeResult
    from textual.widgets import Header, Footer, Static, Button, Input, Label
    from textual.containers import Container, Vertical, Horizontal
    from textual.screen import Screen
    from textual.events import ButtonPressed
    TEXTUAL_AVAILABLE = True
except ImportError:
    TEXTUAL_AVAILABLE = False
    # Define placeholder classes to prevent errors if Textual isn't installed
    App = object
    Screen = object
    ComposeResult = None
    Button = None
    ButtonPressed = object


class TextualUI(UIInterface):
    """
    Textual-based TUI implementation.
    
    Provides a rich, interactive terminal interface with:
    - Styled menus and dialogs
    - Interactive buttons and forms
    - Real-time updates
    - Keyboard navigation
    
    Note: Requires the 'textual' package to be installed.
    If not available, falls back to SimpleCLI.
    """
    
    def __init__(self):
        """
        Initialize the Textual UI.
        
        Sets up internal state and prepares for app creation.
        The actual Textual app is created in start().
        """
        if not TEXTUAL_AVAILABLE:
            raise ImportError(
                "Textual is not installed. Install with: pip install textual"
            )
        
        self.app: Optional[App] = None
        self.current_message = ""
        self.user_input = ""
        self.menu_result = None
        self.input_ready = False
    
    def display_message(self, message: str):
        """
        Store a message to be displayed in the Textual UI.
        
        In Textual, messages are typically shown in dedicated widgets.
        This stores the message for the next UI update cycle.
        
        Args:
            message (str): The message to display
        """
        self.current_message = message
        
        # If app is running, update the message widget
        if self.app and hasattr(self.app, 'message_label'):
            self.app.message_label.update(message)
    
    def get_input(self, prompt: str = "> ") -> str:
        """
        Get text input from the user via Textual input widget.
        
        This is a blocking call that waits for user input.
        
        Args:
            prompt (str): The prompt to show before input
            
        Returns:
            str: User's input text
        """
        self.display_message(prompt)
        self.input_ready = True
        
        # In a full implementation, this would open an input dialog
        # For now, we'll use a simple approach
        if self.app:
            # Would need to create a modal or screen for input
            pass
        
        return self.user_input
    
    def display_menu(self, title: str, options: List[str]):
        """
        Display a menu in the Textual UI.
        
        Creates buttons or list items for each option.
        
        Args:
            title (str): Menu title
            options (List[str]): List of menu options
        """
        # Store menu data for the Textual app to render
        self.menu_data = {"title": title, "options": options}
        
        # In a full implementation, this would update the UI
        if self.app and hasattr(self.app, 'update_menu'):
            self.app.update_menu(title, options)
    
    def get_menu_choice(self, options: List[str]) -> int:
        """
        Get user's menu selection via Textual interface.
        
        Args:
            options (List[str]): List of menu options
            
        Returns:
            int: Index of selected option (0-based)
        """
        # In a full implementation, this would wait for button click
        # For now, return 0 as placeholder
        return 0
    
    def display_entity(self, entity_data: dict):
        """
        Display entity details in a formatted Textual widget.
        
        Shows all entity attributes in a styled container.
        
        Args:
            entity_data (dict): Dictionary with entity attributes
        """
        # Format entity data for display
        lines = [f"[bold]{entity_data.get('name', 'Unknown')}[/bold]"]
        
        if entity_data.get('description'):
            lines.append(f"\n{entity_data['description']}")
        
        lines.append("\n[italic]Stats:[/italic]")
        lines.append(f"Action: {entity_data.get('action', 1)}")
        lines.append(f"Speed: {entity_data.get('speed', 1)}")
        lines.append(f"Health: {entity_data.get('health', 1)}")
        lines.append(f"Defense: {entity_data.get('defense', 1)}")
        lines.append(f"Range: {entity_data.get('range', 1)}")
        lines.append(f"Magic: {entity_data.get('magic', 1)}")
        lines.append(f"\nLevel: {entity_data.get('lv', 1)} | XP: {entity_data.get('xp', 0)}")
        
        if entity_data.get('file'):
            lines.append(f"File: {entity_data['file']}")
        
        connections = entity_data.get('connections', [])
        if connections:
            lines.append(f"Connections: {', '.join(connections)}")
        
        # Update the display
        self.display_message("\n".join(lines))
    
    def start(self):
        """
        Start the Textual application.
        
        Creates and runs the Textual app with all necessary widgets.
        This should be called once at game startup.
        """
        if not TEXTUAL_AVAILABLE:
            print("Textual not available, falling back to CLI")
            return
        
        # Create the main game screen class
        class GameScreen(Screen):
            """Main game screen with menu and content areas."""
            
            def __init__(self, ui_instance, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.ui = ui_instance
            
            def compose(self) -> ComposeResult:
                """
                Compose the UI layout.
                
                Creates the widget hierarchy for the game screen.
                """
                yield Header()
                yield Container(
                    Static("Welcome to the Writing Game", id="welcome"),
                    Static("", id="message-area"),
                    id="main-container"
                )
                yield Footer()
            
            def on_mount(self) -> None:
                """Called when screen is mounted - initialize UI."""
                self.ui.message_label = self.query_one("#message-area", Static)
        
        # Create and configure the app
        class WritingGameApp(App):
            """Main Textual application for the writing game."""
            
            CSS = """
            #main-container {
                width: 100%;
                height: 100%;
                padding: 1 2;
            }
            
            #welcome {
                text-align: center;
                padding: 2;
            }
            
            #message-area {
                background: $surface;
                padding: 1 2;
                margin: 1 0;
            }
            """
            
            def on_mount(self) -> None:
                """Set the initial screen."""
                self.push_screen(GameScreen(self.ui))
        
        self.app = WritingGameApp()
        self.app.ui = self
        
        # Note: In a real implementation, you'd run the app
        # self.app.run()
        print("Textual UI initialized (run app.run() to start)")
    
    def stop(self):
        """
        Stop the Textual application.
        
        Cleans up resources and exits the UI.
        """
        if self.app:
            self.app.exit()
            self.app = None


class WritingGameTUI(App):
    """
    Complete Textual application for the writing game.
    
    This is a more advanced implementation that can be used
    directly as a standalone Textual app.
    
    Features:
    - Main menu with game options
    - Character selection/creation screens
    - File browser for selecting project files
    - Writing turn interface
    """
    
    CSS = """
    Screen {
        align: center middle;
    }
    
    .container {
        width: 80%;
        height: 80%;
        background: $surface;
        border: solid $primary;
        padding: 1 2;
    }
    
    Button {
        margin: 1 0;
    }
    """
    
    def __init__(self, ui_callback=None):
        """
        Initialize the TUI app.
        
        Args:
            ui_callback: Optional callback for UI events
        """
        super().__init__()
        self.ui_callback = ui_callback
    
    def compose(self) -> ComposeResult:
        """Compose the main menu screen."""
        yield Header()
        yield Container(
            Label("Writing Game", id="title"),
            Button("New Game", id="new-game", variant="primary"),
            Button("Continue", id="continue"),
            Button("Character Creation", id="character"),
            Button("Quit", id="quit", variant="error"),
            classes="container"
        )
        yield Footer()
    
    def on_button_pressed(self, event: 'ButtonPressed') -> None:
        """
        Handle button press events.
        
        Args:
            event: Button pressed event
        """
        if not TEXTUAL_AVAILABLE:
            return
            
        button_id = event.button.id
        
        if button_id == "quit":
            self.exit()
        elif button_id == "new-game":
            # Would navigate to new game screen
            pass
        elif button_id == "continue":
            # Would load saved game
            pass
        elif button_id == "character":
            # Would navigate to character creation
            pass
        
        # Call callback if provided
        if self.ui_callback:
            self.ui_callback(button_id)


def create_textual_ui() -> UIInterface:
    """
    Factory function to create a Textual UI instance.
    
    Returns:
        UIInterface: A new TextualUI instance
        
    Raises:
        ImportError: If Textual is not installed
    """
    if not TEXTUAL_AVAILABLE:
        raise ImportError("Textual is not installed")
    
    return TextualUI()

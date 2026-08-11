"""
ui/interface.py - Abstract UI interface for the writing game

This module defines an abstract base class for UI implementations.
It allows the game to work with either:
1. Textual TUI (primary, rich terminal interface)
2. Basic CLI (fallback when Textual is not available)

The abstraction ensures the game logic doesn't need to know which
UI is being used - it just calls standard methods.
"""

from abc import ABC, abstractmethod
from typing import Optional, List


class UIInterface(ABC):
    """
    Abstract base class for all UI implementations.
    
    Any UI class (Textual or CLI) must implement these methods.
    This ensures consistent behavior regardless of which UI is active.
    
    Methods:
        display_message: Show a message to the user
        get_input: Get text input from the user
        display_menu: Show a menu with options
        get_menu_choice: Get user's menu selection
        display_entity: Show entity details
        start: Initialize and start the UI
        stop: Clean up and close the UI
    """
    
    @abstractmethod
    def display_message(self, message: str):
        """
        Display a message to the user.
        
        Args:
            message (str): The message to display
        """
        pass
    
    @abstractmethod
    def get_input(self, prompt: str = "> ") -> str:
        """
        Get text input from the user.
        
        Args:
            prompt (str): The prompt to show before input
            
        Returns:
            str: User's input text
        """
        pass
    
    @abstractmethod
    def display_menu(self, title: str, options: List[str]):
        """
        Display a menu with titled options.
        
        Args:
            title (str): Menu title
            options (List[str]): List of menu options
        """
        pass
    
    @abstractmethod
    def get_menu_choice(self, options: List[str]) -> int:
        """
        Get user's menu selection.
        
        Args:
            options (List[str]): List of menu options
            
        Returns:
            int: Index of selected option (0-based)
        """
        pass
    
    @abstractmethod
    def display_entity(self, entity_data: dict):
        """
        Display detailed information about an entity.
        
        Args:
            entity_data (dict): Dictionary with entity attributes
        """
        pass
    
    @abstractmethod
    def start(self):
        """
        Initialize and start the UI.
        
        Called when the game begins to set up the interface.
        """
        pass
    
    @abstractmethod
    def stop(self):
        """
        Clean up and close the UI.
        
        Called when the game ends to properly shut down the interface.
        """
        pass
    
    def confirm(self, message: str) -> bool:
        """
        Ask the user for yes/no confirmation.
        
        This is a convenience method with a default implementation.
        Subclasses can override for better UI-specific behavior.
        
        Args:
            message (str): Confirmation message
            
        Returns:
            bool: True if user confirms, False otherwise
        """
        response = self.get_input(f"{message} (y/n): ").lower()
        return response in ['y', 'yes']

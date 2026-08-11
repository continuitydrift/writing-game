"""
ui/cli.py - Basic Command Line Interface fallback

This module provides a simple text-based CLI that works without
any external dependencies. It's used when Textual is not installed.

While less visually appealing than Textual, it ensures the game
is always playable regardless of installed packages.
"""

from typing import List
from .interface import UIInterface


class SimpleCLI(UIInterface):
    """
    Simple command-line interface implementation.
    
    This is the fallback UI when Textual is not available.
    It uses basic print() and input() functions for all interactions.
    
    Despite being simple, it implements all required UI methods
    to ensure full game functionality.
    """
    
    def __init__(self):
        """
        Initialize the CLI interface.
        
        Currently no special setup needed, but this allows
        for future initialization logic if required.
        """
        pass
    
    def display_message(self, message: str):
        """
        Display a message to the user using print().
        
        Args:
            message (str): The message to display
        """
        print("\n" + message)
    
    def get_input(self, prompt: str = "> ") -> str:
        """
        Get text input from the user using input().
        
        Args:
            prompt (str): The prompt to show before input
            
        Returns:
            str: User's input text (stripped of leading/trailing whitespace)
        """
        try:
            return input(prompt).strip()
        except EOFError:
            # Handle case where input stream is closed (e.g., piping)
            return ""
    
    def display_menu(self, title: str, options: List[str]):
        """
        Display a formatted menu with numbered options.
        
        Example output:
        === Menu Title ===
        1. Option One
        2. Option Two
        3. Option Three
        
        Args:
            title (str): Menu title
            options (List[str]): List of menu options
        """
        print(f"\n=== {title} ===")
        for i, option in enumerate(options, 1):
            print(f"{i}. {option}")
    
    def get_menu_choice(self, options: List[str]) -> int:
        """
        Get user's menu selection with validation.
        
        Keeps prompting until user enters a valid number.
        
        Args:
            options (List[str]): List of menu options
            
        Returns:
            int: Index of selected option (0-based)
        """
        while True:
            try:
                # Get input and convert to integer
                choice = input(f"\nEnter choice (1-{len(options)}): ").strip()
                choice_num = int(choice)
                
                # Validate range (convert to 0-based index)
                if 1 <= choice_num <= len(options):
                    return choice_num - 1
                else:
                    print(f"Please enter a number between 1 and {len(options)}")
            
            except ValueError:
                # Handle non-numeric input
                print("Invalid input. Please enter a number.")
            except EOFError:
                # Handle EOF gracefully
                return 0
    
    def display_entity(self, entity_data: dict):
        """
        Display detailed entity information in a formatted way.
        
        Shows all entity attributes in a readable format.
        
        Args:
            entity_data (dict): Dictionary with entity attributes
        """
        print("\n" + "=" * 40)
        print(f"  {entity_data.get('name', 'Unknown')}")
        print("=" * 40)
        
        # Show description if available
        if entity_data.get('description'):
            print(f"\n{entity_data['description']}")
        
        # Show stats section
        print("\n--- Stats ---")
        print(f"Action:   {entity_data.get('action', 1)}")
        print(f"Speed:    {entity_data.get('speed', 1)}")
        print(f"Health:   {entity_data.get('health', 1)}")
        print(f"Defense:  {entity_data.get('defense', 1)}")
        print(f"Range:    {entity_data.get('range', 1)}")
        print(f"Magic:    {entity_data.get('magic', 1)}")
        
        # Show progression info
        print(f"\nLevel: {entity_data.get('lv', 1)} | XP: {entity_data.get('xp', 0)}")
        
        # Show file association if any
        if entity_data.get('file'):
            print(f"File: {entity_data['file']}")
        
        # Show connections if any
        connections = entity_data.get('connections', [])
        if connections:
            print(f"Connections: {', '.join(connections)}")
        
        # Show notes if any
        if entity_data.get('notes'):
            print(f"\nNotes: {entity_data['notes']}")
        
        print("=" * 40)
    
    def start(self):
        """
        Initialize the CLI interface.
        
        For CLI, this just displays a welcome message.
        No special setup required.
        """
        print("\n" + "=" * 50)
        print("  Welcome to the Writing Game!")
        print("  Running in basic CLI mode")
        print("=" * 50)
    
    def stop(self):
        """
        Clean up the CLI interface.
        
        For CLI, this just displays a goodbye message.
        No special cleanup required.
        """
        print("\nThank you for playing!")
        print("=" * 50)


def create_cli() -> UIInterface:
    """
    Factory function to create a CLI instance.
    
    This provides a consistent interface for creating UI objects.
    
    Returns:
        UIInterface: A new SimpleCLI instance
    """
    return SimpleCLI()

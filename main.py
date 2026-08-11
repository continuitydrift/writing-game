#!/usr/bin/env python3
"""
main.py - Entry point for the Writing Game

This is the main entry point that starts the game.
It handles:
- UI initialization (Textual or CLI fallback)
- Database setup
- Character selection/creation
- Main game loop

Usage:
    python main.py
    
Or make it executable:
    ./main.py
"""

import sys
from pathlib import Path

# Add the current directory to the path for imports
sys.path.insert(0, str(Path(__file__).parent))

from game.database import GameDatabase
from gameplay.character import CharacterManager, CharacterCreator
from ui.factory import create_ui
from gameplay.writing_turn import WritingTurn


def show_main_menu(ui):
    """
    Display the main menu and get user choice.
    
    Args:
        ui: UI interface instance
        
    Returns:
        int: Index of selected option
    """
    options = [
        "New Game",
        "Continue Game", 
        "Character Creation",
        "View Characters",
        "Quit"
    ]
    ui.display_menu("Writing Game - Main Menu", options)
    return ui.get_menu_choice(options)


def character_selection_menu(ui, character_manager):
    """
    Let the user select an existing character.
    
    Args:
        ui: UI interface instance
        character_manager: CharacterManager instance
        
    Returns:
        str: Selected character name, or None if cancelled
    """
    characters = character_manager.get_all_characters()
    
    if not characters:
        ui.display_message("No characters found.")
        return None
    
    # Build options list
    options = [f"{char.name} (Lv.{char.lv})" for char in characters]
    options.append("Back")
    
    ui.display_menu("Select Character", options)
    choice = ui.get_menu_choice(options)
    
    if choice == len(options) - 1:
        return None
    
    return characters[choice].name


def create_character_flow(ui, character_manager):
    """
    Guide the user through character creation.
    
    Args:
        ui: UI interface instance
        character_manager: CharacterManager instance
        
    Returns:
        Entity: The created character
    """
    creator = character_manager.creator
    
    ui.display_message("\n=== Character Creation ===")
    
    # Get character name
    name = ui.get_input("Enter character name: ")
    if not name:
        name = "Unnamed Writer"
    
    # Get character description
    description = ui.get_input("Enter character description: ")
    if not description:
        description = "A wandering writer."
    
    # Ask if user wants to roll stats or enter manually
    stat_options = ["Roll Stats (Random)", "Enter Stats Manually"]
    ui.display_menu("Stat Generation Method", stat_options)
    stat_choice = ui.get_menu_choice(stat_options)
    
    if stat_choice == 0:
        # Roll stats
        stats = creator.roll_stats()
        ui.display_message(f"\nRolled stats: {stats}")
    else:
        # Manual entry
        ui.display_message("\nEnter 6 unique stats (1-6, no duplicates)")
        stats = []
        while len(stats) < 6:
            try:
                val = int(ui.get_input(f"Stat {len(stats)+1}: "))
                if val < 1 or val > 6:
                    ui.display_message("Stat must be between 1 and 6")
                    continue
                if val in stats:
                    ui.display_message("Duplicate value not allowed")
                    continue
                stats.append(val)
            except ValueError:
                ui.display_message("Please enter a number")
        
        ui.display_message(f"\nYour stats: {stats}")
    
    # Create the character
    try:
        character = creator.create_character(name, description, stats)
        character_manager.save_character(character)
        ui.display_message(f"\nCreated {character.name}!")
        ui.display_entity(character.to_dict())
        return character
    except ValueError as e:
        ui.display_message(f"Error creating character: {e}")
        return None


def view_characters(ui, character_manager):
    """
    Display all characters.
    
    Args:
        ui: UI interface instance
        character_manager: CharacterManager instance
    """
    characters = character_manager.get_all_characters()
    
    if not characters:
        ui.display_message("No characters found.")
        return
    
    for char in characters:
        ui.display_message(f"\n{char.name} (Level {char.lv})")
        ui.display_message(f"  {char.description}")
        ui.display_message(f"  Stats: {char.get_stat_summary()}")
        ui.display_message(f"  XP: {char.xp}")


def play_writing_turn(ui, character, db_path):
    """
    Start a writing turn with the selected character.
    
    Args:
        ui: UI interface instance
        character: Entity - the active character
        db_path: Path to database for saving progress
        
    Returns:
        bool: True if game should continue
    """
    writing_turn = WritingTurn(character, ui, base_path=".")
    
    # Start the turn
    writing_turn.start_turn()
    
    # Select a file to work on
    selected_file = writing_turn.select_file()
    
    if not selected_file:
        ui.display_message("No file selected. Returning to menu.")
        return True
    
    ui.display_message(f"\nWorking on: {selected_file}")
    
    # Get action options
    action_options = writing_turn.get_action_options()
    options_list = list(action_options.keys())
    options_display = [f"{k.capitalize()}: {v}" for k, v in action_options.items()]
    options_display.append("End Turn")
    
    # Let user take actions
    while True:
        ui.display_menu("Choose Action", options_display)
        choice = ui.get_menu_choice(options_display)
        
        if choice == len(options_display) - 1:
            # End turn
            break
        
        stat_name = options_list[choice]
        action_desc = ui.get_input(f"Describe your {stat_name} action: ")
        
        if action_desc:
            writing_turn.use_stat(stat_name, action_desc)
    
    # End the turn
    summary = writing_turn.end_turn()
    
    ui.display_message("\n=== Turn Summary ===")
    ui.display_message(f"Actions taken: {summary['actions']}")
    ui.display_message(f"XP earned: {summary['xp_earned']}")
    ui.display_message(f"Total XP: {summary['total_xp']}")
    ui.display_message(f"Level: {summary['level']}")
    
    if summary['leveled_up']:
        ui.display_message("*** LEVEL UP! ***")
    
    # Save character progress
    db = GameDatabase(db_path)
    db.save_entity(character)
    db.save_game_state(character.name, selected_file, summary['turn'])
    db.close()
    
    return True


def new_game(ui, character_manager):
    """
    Start a new game flow.
    
    Args:
        ui: UI interface instance
        character_manager: CharacterManager instance
        
    Returns:
        str: Name of active character, or None if cancelled
    """
    ui.display_message("\n=== New Game ===")
    
    # Ensure Drift exists
    character_manager.ensure_drift_exists()
    
    # Offer to create new character or use existing
    options = ["Create New Character", "Use Existing Character", "Cancel"]
    ui.display_menu("New Game Options", options)
    choice = ui.get_menu_choice(options)
    
    if choice == 2:
        return None
    
    if choice == 0:
        # Create new character
        character = create_character_flow(ui, character_manager)
        if character:
            return character.name
        return None
    else:
        # Use existing
        return character_selection_menu(ui, character_manager)


def continue_game(ui, character_manager, db):
    """
    Continue a saved game.
    
    Args:
        ui: UI interface instance
        character_manager: CharacterManager instance
        db: GameDatabase instance
        
    Returns:
        str: Name of active character, or None if no save found
    """
    game_state = db.load_game_state()
    
    if not game_state:
        ui.display_message("No saved game found.")
        return None
    
    character_name = game_state.get('current_character')
    if not character_name:
        ui.display_message("No character found in saved game.")
        return None
    
    character = character_manager.get_character(character_name)
    if not character:
        ui.display_message(f"Character '{character_name}' not found.")
        return None
    
    ui.display_message(f"\nContinuing as {character.name}")
    ui.display_message(f"Last file: {game_state.get('last_file', 'None')}")
    ui.display_message(f"Turn count: {game_state.get('turn_count', 0)}")
    
    return character_name


def main():
    """
    Main entry point for the Writing Game.
    
    Initializes the UI, database, and runs the main game loop.
    """
    # Initialize UI
    ui = create_ui()
    ui.start()
    
    try:
        # Initialize database
        db_path = "data/game.db"
        db = GameDatabase(db_path)
        db.create_tables()
        
        # Initialize character manager
        character_manager = CharacterManager(db)
        
        # Check for existing game state
        game_state = db.load_game_state()
        
        if game_state:
            ui.display_message("\nWelcome back! Saved game found.")
        else:
            ui.display_message("\nWelcome to the Writing Game!")
            db.initialize_with_drift()
        
        # Main game loop
        active_character_name = None
        
        while True:
            # If no active character, show main menu
            if not active_character_name:
                choice = show_main_menu(ui)
                
                if choice == 0:
                    # New Game
                    active_character_name = new_game(ui, character_manager)
                
                elif choice == 1:
                    # Continue Game
                    active_character_name = continue_game(ui, character_manager, db)
                    if not active_character_name:
                        # No save found, offer new game
                        active_character_name = new_game(ui, character_manager)
                
                elif choice == 2:
                    # Character Creation
                    create_character_flow(ui, character_manager)
                
                elif choice == 3:
                    # View Characters
                    view_characters(ui, character_manager)
                
                elif choice == 4:
                    # Quit
                    ui.display_message("\nThank you for playing!")
                    break
            
            else:
                # We have an active character - offer gameplay options
                character = character_manager.get_character(active_character_name)
                if not character:
                    active_character_name = None
                    continue
                
                ui.display_message(f"\nActive Character: {character.name} (Lv.{character.lv})")
                
                gameplay_options = [
                    "Start Writing Turn",
                    "View Character",
                    "Switch Character",
                    "Save & Quit to Menu"
                ]
                ui.display_menu("Game Menu", gameplay_options)
                gameplay_choice = ui.get_menu_choice(gameplay_options)
                
                if gameplay_choice == 0:
                    # Start Writing Turn
                    play_writing_turn(ui, character, db_path)
                
                elif gameplay_choice == 1:
                    # View Character
                    ui.display_entity(character.to_dict())
                
                elif gameplay_choice == 2:
                    # Switch Character
                    active_character_name = None
                
                elif gameplay_choice == 3:
                    # Save & Quit to Menu
                    db.save_game_state(character.name, character.file, 0)
                    ui.display_message("Game saved.")
                    active_character_name = None
        
        db.close()
        
    finally:
        ui.stop()


if __name__ == "__main__":
    main()

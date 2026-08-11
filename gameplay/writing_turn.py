"""
gameplay/writing_turn.py - Writing turn mechanics

This module handles the core gameplay loop of the writing game:
- Selecting a file to work with
- Managing writing turns
- Tracking progress and stats usage
- Integrating with project files in the same directory

According to the README:
"This game is meant to live in the same folder, I think, as the 
project files you are working on. It should therefore be lightweight."
"""

from typing import Optional, List, Dict
from pathlib import Path
import os

from game.entity import Entity
from ui.interface import UIInterface


class FileSelector:
    """
    Handles file selection for writing turns.
    
    Scans the current directory (and optionally subdirectories)
    for markdown and text files that can be worked on.
    
    Features:
    - Filter by file extension (.md, .txt, etc.)
    - Exclude system/hidden files
    - Show file metadata (size, modified date)
    """
    
    # Default file extensions to include
    DEFAULT_EXTENSIONS = ['.md', '.txt', '.rst', '.org']
    
    # Files/directories to exclude
    EXCLUDE_PATTERNS = [
        '.git',
        '__pycache__',
        'node_modules',
        '.venv',
        'venv',
        '*.pyc',
        '*.db',
        '.DS_Store'
    ]
    
    def __init__(self, base_path: str = "."):
        """
        Initialize the file selector.
        
        Args:
            base_path (str): Base directory to scan. Defaults to current directory.
        """
        self.base_path = Path(base_path).resolve()
    
    def scan_files(
        self, 
        extensions: Optional[List[str]] = None,
        recursive: bool = False,
        max_depth: int = 3
    ) -> List[Dict]:
        """
        Scan for available files to work on.
        
        Args:
            extensions (Optional[List[str]]): File extensions to include.
                If None, uses DEFAULT_EXTENSIONS.
            recursive (bool): Whether to scan subdirectories.
            max_depth (int): Maximum directory depth for recursive scan.
        
        Returns:
            List[Dict]: List of file info dictionaries with keys:
                - path: Full file path
                - name: File name
                - relative_path: Path relative to base_path
                - size: File size in bytes
                - extension: File extension
        """
        if extensions is None:
            extensions = self.DEFAULT_EXTENSIONS
        
        files = []
        
        # Determine scan method
        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"
        
        # Scan for files
        for file_path in self.base_path.glob(pattern):
            # Skip directories
            if not file_path.is_file():
                continue
            
            # Check extension
            if file_path.suffix.lower() not in extensions:
                continue
            
            # Check exclusions
            if self._should_exclude(file_path):
                continue
            
            # Get file info
            try:
                stat = file_path.stat()
                file_info = {
                    'path': str(file_path),
                    'name': file_path.name,
                    'relative_path': str(file_path.relative_to(self.base_path)),
                    'size': stat.st_size,
                    'extension': file_path.suffix.lower()
                }
                files.append(file_info)
            except (OSError, ValueError):
                # Skip files we can't access
                continue
        
        # Sort by name
        files.sort(key=lambda x: x['name'].lower())
        
        return files
    
    def _should_exclude(self, file_path: Path) -> bool:
        """
        Check if a file should be excluded based on patterns.
        
        Args:
            file_path (Path): File path to check
            
        Returns:
            bool: True if should be excluded
        """
        path_str = str(file_path)
        name = file_path.name
        
        for pattern in self.EXCLUDE_PATTERNS:
            if pattern in path_str or name == pattern or name.startswith('.'):
                # Check if it matches any exclusion pattern
                if pattern.startswith('*'):
                    if name.endswith(pattern[1:]):
                        return True
                elif pattern in path_str:
                    return True
        
        return False
    
    def format_file_list(self, files: List[Dict]) -> List[str]:
        """
        Format file list for display in UI.
        
        Args:
            files (List[Dict]): List of file info dictionaries
            
        Returns:
            List[str]: Formatted strings for display
        """
        formatted = []
        
        for f in files:
            size_kb = f['size'] / 1024
            formatted.append(
                f"{f['relative_path']} ({size_kb:.1f} KB)"
            )
        
        return formatted


class WritingTurn:
    """
    Manages a single writing turn in the game.
    
    A writing turn consists of:
    1. Selecting a file to work on
    2. Using character stats to influence the work
    3. Tracking what was accomplished
    4. Earning XP based on productivity
    
    Attributes:
        character (Entity): The active character
        current_file (str): Currently selected file
        turn_number (int): Current turn number
    """
    
    def __init__(
        self, 
        character: Entity, 
        ui: UIInterface,
        base_path: str = "."
    ):
        """
        Initialize a writing turn.
        
        Args:
            character (Entity): The active character
            ui (UIInterface): UI for user interaction
            base_path (str): Base path for file scanning
        """
        self.character = character
        self.ui = ui
        self.file_selector = FileSelector(base_path)
        self.current_file: Optional[str] = None
        self.turn_number = 0
        self.actions_taken: List[Dict] = []
    
    def select_file(self) -> Optional[str]:
        """
        Let the user select a file to work on.
        
        Displays available files and gets user choice.
        
        Returns:
            Optional[str]: Selected file path, or None if cancelled
        """
        # Scan for files
        files = self.file_selector.scan_files()
        
        if not files:
            self.ui.display_message("No suitable files found in current directory.")
            return None
        
        # Format for display
        options = self.file_selector.format_file_list(files)
        options.append("Cancel")
        
        # Show menu
        self.ui.display_menu("Select a file to work on", options)
        
        # Get choice
        choice_idx = self.ui.get_menu_choice(options)
        
        if choice_idx == len(options) - 1:
            # User chose "Cancel"
            return None
        
        # Store and return selected file
        self.current_file = files[choice_idx]['path']
        return self.current_file
    
    def start_turn(self) -> bool:
        """
        Start a new writing turn.
        
        Returns:
            bool: True if turn started successfully
        """
        self.turn_number += 1
        self.actions_taken = []
        
        self.ui.display_message(f"\n=== Turn {self.turn_number} ===")
        self.ui.display_message(f"Character: {self.character.name}")
        self.ui.display_message(f"Stats: {self.character.get_stat_summary()}")
        
        return True
    
    def use_stat(self, stat_name: str, action_description: str) -> bool:
        """
        Use a character stat for a writing action.
        
        Different stats enable different types of actions:
        - Action: Active writing, editing
        - Speed: Quick drafts, rapid iteration
        - Health: Sustained focus sessions
        - Defense: Resisting distractions
        - Range: Research, exploring new topics
        - Magic: Creative insights, brainstorming
        
        Args:
            stat_name (str): Name of stat to use
            action_description (str): Description of the action taken
            
        Returns:
            bool: True if action was successful
        """
        # Validate stat name
        valid_stats = ['action', 'speed', 'health', 'defense', 'range', 'magic']
        if stat_name not in valid_stats:
            self.ui.display_message(f"Invalid stat: {stat_name}")
            return False
        
        # Get stat value
        stat_value = getattr(self.character, stat_name)
        
        # Record the action
        action_record = {
            'turn': self.turn_number,
            'stat': stat_name,
            'value': stat_value,
            'description': action_description,
            'file': self.current_file
        }
        self.actions_taken.append(action_record)
        
        # Calculate XP gain (based on stat value)
        xp_gain = stat_value * 10
        self.character.xp += xp_gain
        
        self.ui.display_message(
            f"Used {stat_name} ({stat_value}): {action_description}\n"
            f"Gained {xp_gain} XP"
        )
        
        return True
    
    def end_turn(self) -> Dict:
        """
        End the current writing turn.
        
        Calculates bonuses, checks for level ups, and returns summary.
        
        Returns:
            Dict: Turn summary with stats and rewards
        """
        # Calculate total XP earned this turn
        turn_xp = sum(a['value'] * 10 for a in self.actions_taken)
        
        # Check for level up (simple formula: level up every 100 XP)
        level_ups = self.character.xp // 100
        new_level = 1 + level_ups
        
        leveled_up = False
        if new_level > self.character.lv:
            self.character.lv = new_level
            leveled_up = True
            self.ui.display_message(f"\n*** LEVEL UP! Now level {new_level}! ***")
        
        # Create summary
        summary = {
            'turn': self.turn_number,
            'actions': len(self.actions_taken),
            'xp_earned': turn_xp,
            'total_xp': self.character.xp,
            'level': self.character.lv,
            'leveled_up': leveled_up,
            'file': self.current_file
        }
        
        return summary
    
    def get_action_options(self) -> Dict[str, str]:
        """
        Get available actions based on character stats.
        
        Returns:
            Dict[str, str]: Mapping of stat names to action descriptions
        """
        return {
            'action': 'Active writing or editing session',
            'speed': 'Quick draft or rapid iteration',
            'health': 'Sustained focus session',
            'defense': 'Resist distractions and stay on task',
            'range': 'Research or explore new topics',
            'magic': 'Creative brainstorming or insight'
        }

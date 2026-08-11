"""
gameplay/character.py - Character creation and management

This module handles:
- Creating new characters with stat allocation
- Rolling stats with the unique number rule (1-6, no duplicates)
- Manual stat entry with validation
- Loading existing characters
- Selecting the starting character (Drift or custom)

According to the README:
"You can either roll for stats or enter them manually 
(no more than 1 stat per number, i.e. only one 2, one 6, etc.)"
"""

from typing import List, Optional, Tuple
import random

from game.entity import Entity, validate_stat_rolling, generate_unique_stats
from game.database import GameDatabase


class CharacterCreator:
    """
    Handles character creation with stat rolling or manual entry.
    
    Provides methods for:
    - Rolling random unique stats (permutation of 1-6)
    - Manual stat entry with validation
    - Assigning stats to specific attributes
    - Creating the final Entity object
    
    Usage:
        creator = CharacterCreator()
        stats = creator.roll_stats()
        entity = creator.create_character("MyChar", "A brave writer", stats)
    """
    
    # Stat names in order for assignment
    STAT_NAMES = ['action', 'speed', 'health', 'defense', 'range', 'magic']
    
    def __init__(self):
        """
        Initialize the character creator.
        
        Sets up internal state for tracking stat assignments.
        """
        self.rolled_stats: Optional[List[int]] = None
    
    def roll_stats(self) -> List[int]:
        """
        Roll for stats using the unique number rule.
        
        Generates a random permutation of [1, 2, 3, 4, 5, 6].
        Each number appears exactly once.
        
        Returns:
            List[int]: List of 6 unique stat values (1-6)
        
        Example:
            >>> creator = CharacterCreator()
            >>> stats = creator.roll_stats()
            >>> print(stats)  # e.g., [3, 1, 6, 2, 5, 4]
        """
        self.rolled_stats = generate_unique_stats()
        return self.rolled_stats
    
    def validate_manual_stats(self, stats: List[int]) -> Tuple[bool, str]:
        """
        Validate manually entered stats.
        
        Checks that:
        - Exactly 6 stats provided
        - All stats are in range 1-6
        - No duplicate values (unique number rule)
        
        Args:
            stats (List[int]): List of stat values to validate
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
                - is_valid: True if stats are valid
                - error_message: Description of issue (empty if valid)
        """
        # Check count
        if len(stats) != 6:
            return False, f"Expected 6 stats, got {len(stats)}"
        
        # Check range
        for i, stat in enumerate(stats):
            if not isinstance(stat, int):
                return False, f"Stat {i+1} must be an integer"
            if stat < 1 or stat > 6:
                return False, f"Stat {i+1} must be between 1 and 6, got {stat}"
        
        # Check uniqueness
        if len(set(stats)) != 6:
            duplicates = [x for x in stats if stats.count(x) > 1]
            return False, f"Duplicate values not allowed: {set(duplicates)}"
        
        return True, ""
    
    def assign_stats_to_attributes(
        self, 
        stats: List[int], 
        assignment_order: Optional[List[str]] = None
    ) -> dict:
        """
        Assign rolled/manual stats to specific character attributes.
        
        By default, assigns in standard order:
        [action, speed, health, defense, range, magic]
        
        Can customize assignment order if desired.
        
        Args:
            stats (List[int]): List of 6 stat values
            assignment_order (Optional[List[str]]): Custom order of attribute names.
                If None, uses default STAT_NAMES order.
        
        Returns:
            dict: Dictionary mapping attribute names to values
        
        Example:
            >>> stats = [1, 2, 3, 4, 5, 6]
            >>> assign_stats_to_attributes(stats)
            {'action': 1, 'speed': 2, 'health': 3, ...}
        """
        if assignment_order is None:
            assignment_order = self.STAT_NAMES
        
        if len(stats) != 6:
            raise ValueError(f"Expected 6 stats, got {len(stats)}")
        
        if len(assignment_order) != 6:
            raise ValueError(f"Expected 6 attribute names, got {len(assignment_order)}")
        
        # Create mapping
        return {
            attr: stats[i] 
            for i, attr in enumerate(assignment_order)
        }
    
    def create_character(
        self,
        name: str,
        description: str,
        stats: Optional[List[int]] = None,
        stat_assignment: Optional[dict] = None,
        notes: str = "",
        file: str = ""
    ) -> Entity:
        """
        Create a new character Entity with the given stats.
        
        Args:
            name (str): Character name
            description (str): Character description
            stats (Optional[List[int]]): List of 6 stat values.
                If None, rolls new stats automatically.
            stat_assignment (Optional[dict]): Custom mapping of stat names to values.
                If provided, overrides the stats list assignment.
            notes (str): Additional notes about the character
            file (str): Associated file path
        
        Returns:
            Entity: The created character entity
        
        Raises:
            ValueError: If stats are invalid
        
        Example:
            >>> creator = CharacterCreator()
            >>> char = creator.create_character(
            ...     "Drift",
            ...     "A wandering writer",
            ...     stats=[3, 4, 5, 2, 1, 6]
            ... )
        """
        # Roll stats if not provided
        if stats is None:
            stats = self.roll_stats()
        
        # Validate stats
        is_valid, error_msg = self.validate_manual_stats(stats)
        if not is_valid:
            raise ValueError(f"Invalid stats: {error_msg}")
        
        # Assign stats to attributes
        if stat_assignment is None:
            stat_assignment = self.assign_stats_to_attributes(stats)
        
        # Create the entity
        entity = Entity(
            name=name,
            description=description,
            action=stat_assignment.get('action', stats[0]),
            speed=stat_assignment.get('speed', stats[1]),
            health=stat_assignment.get('health', stats[2]),
            defense=stat_assignment.get('defense', stats[3]),
            range=stat_assignment.get('range', stats[4]),
            magic=stat_assignment.get('magic', stats[5]),
            xp=0,
            lv=1,
            notes=notes,
            file=file,
            connections=[]
        )
        
        return entity
    
    def create_drift(self) -> Entity:
        """
        Create Drift, the default starting character.
        
        Drift has balanced stats and is always available as a 
        starting option when no saved game exists.
        
        Returns:
            Entity: The Drift character entity
        """
        drift = Entity(
            name="Drift",
            description="The wandering writer, seeking stories in the code.",
            action=3,
            speed=3,
            health=4,
            defense=3,
            range=2,
            magic=3,
            xp=0,
            lv=1,
            notes="Starting character for new games.",
            file="",
            connections=[]
        )
        return drift


class CharacterManager:
    """
    Manages character loading, saving, and selection.
    
    Interfaces with the database to:
    - Load existing characters
    - Save new characters
    - Get list of available characters
    - Set active character
    """
    
    def __init__(self, database: GameDatabase):
        """
        Initialize the character manager.
        
        Args:
            database (GameDatabase): Database instance for persistence
        """
        self.db = database
        self.creator = CharacterCreator()
        self.active_character: Optional[Entity] = None
    
    def get_all_characters(self) -> List[Entity]:
        """
        Get all character entities from the database.
        
        Returns:
            List[Entity]: List of all characters
        """
        all_entities = self.db.get_all_entities()
        # Filter for character-like entities (could add more sophisticated filtering)
        return all_entities
    
    def get_character(self, name: str) -> Optional[Entity]:
        """
        Load a specific character by name.
        
        Args:
            name (str): Character name
            
        Returns:
            Optional[Entity]: The character, or None if not found
        """
        return self.db.load_entity(name)
    
    def save_character(self, character: Entity):
        """
        Save a character to the database.
        
        Args:
            character (Entity): Character to save
        """
        self.db.save_entity(character)
    
    def create_new_character(
        self,
        name: str,
        description: str,
        stats: Optional[List[int]] = None
    ) -> Entity:
        """
        Create and save a new character.
        
        Args:
            name (str): Character name
            description (str): Character description
            stats (Optional[List[int]]): Stats list. If None, rolls automatically.
        
        Returns:
            Entity: The created character
        """
        character = self.creator.create_character(
            name=name,
            description=description,
            stats=stats
        )
        self.save_character(character)
        return character
    
    def set_active_character(self, name: str) -> bool:
        """
        Set the active character by name.
        
        Args:
            name (str): Character name
            
        Returns:
            bool: True if successful, False if character not found
        """
        character = self.get_character(name)
        if character:
            self.active_character = character
            return True
        return False
    
    def get_active_character(self) -> Optional[Entity]:
        """
        Get the currently active character.
        
        Returns:
            Optional[Entity]: Active character or None
        """
        return self.active_character
    
    def ensure_drift_exists(self):
        """
        Ensure Drift exists in the database.
        
        Creates Drift if not already present.
        Called during game initialization.
        """
        drift = self.get_character("Drift")
        if not drift:
            drift = self.creator.create_drift()
            self.save_character(drift)
            print("Created Drift, the starting character.")

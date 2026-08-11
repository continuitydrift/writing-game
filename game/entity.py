"""
game/entity.py - Entity class definition

Entities are the core building blocks of the game. They represent:
- People (characters, NPCs)
- Places (locations, areas)
- Things (items, objects)
- Events (happenings, story beats)

All entities share a common structure with stats ranging from 1-6.
This file defines the Entity class with validation and helper methods.
"""

from dataclasses import dataclass, field
from typing import List, Optional
import re


@dataclass
class Entity:
    """
    Entity class representing people, places, things, or events in the game.
    
    Attributes:
        name (str): The entity's name
        description (str): Description of the entity
        action (int): Action stat (1-6)
        speed (int): Speed stat (1-6)
        health (int): Health stat (1-6)
        defense (int): Defense stat (1-6)
        range (int): Range stat (1-6)
        magic (int): Magic stat (1-6)
        xp (int): Experience points
        lv (int): Level
        notes (str): Additional notes about the entity
        file (str): Associated file path
        connections (List[str]): List of connected entity names (max 6, not exceeding level)
    """
    
    # Basic identity fields
    name: str
    description: str = ""
    
    # Core stats - all must be between 1 and 6
    action: int = 1
    speed: int = 1
    health: int = 1
    defense: int = 1
    range: int = 1
    magic: int = 1
    
    # Progression fields
    xp: int = 0
    lv: int = 1
    
    # Metadata
    notes: str = ""
    file: str = ""
    
    # Relationships - list of entity names this entity is connected to
    connections: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """
        Validate the entity after initialization.
        
        This method is automatically called by dataclasses after __init__.
        It ensures all stats are within the valid range (1-6).
        """
        self._validate_stats()
        self._validate_connections()
    
    def _validate_stats(self):
        """
        Validate that all stats are within the range 1-6.
        
        Raises:
            ValueError: If any stat is outside the valid range
        """
        stat_fields = ['action', 'speed', 'health', 'defense', 'range', 'magic']
        
        for stat_name in stat_fields:
            value = getattr(self, stat_name)
            
            # Check if value is an integer
            if not isinstance(value, int):
                raise ValueError(f"{stat_name} must be an integer, got {type(value)}")
            
            # Check if value is in valid range
            if value < 1 or value > 6:
                raise ValueError(f"{stat_name} must be between 1 and 6, got {value}")
    
    def _validate_connections(self):
        """
        Validate that connections don't exceed limits.
        
        Rules:
        - Maximum 6 connections
        - Cannot exceed entity's level
        
        Raises:
            ValueError: If connection limits are exceeded
        """
        if len(self.connections) > 6:
            raise ValueError(f"Entity cannot have more than 6 connections, got {len(self.connections)}")
        
        if len(self.connections) > self.lv:
            raise ValueError(
                f"Entity connections ({len(self.connections)}) cannot exceed level ({self.lv})"
            )
    
    def add_connection(self, entity_name: str) -> bool:
        """
        Add a connection to another entity.
        
        Args:
            entity_name (str): Name of the entity to connect to
            
        Returns:
            bool: True if connection was added, False if already exists or limit reached
        """
        # Don't add duplicate connections
        if entity_name in self.connections:
            return False
        
        # Check if we've reached the connection limit
        max_connections = min(6, self.lv)
        if len(self.connections) >= max_connections:
            return False
        
        self.connections.append(entity_name)
        return True
    
    def remove_connection(self, entity_name: str) -> bool:
        """
        Remove a connection to another entity.
        
        Args:
            entity_name (str): Name of the entity to disconnect from
            
        Returns:
            bool: True if connection was removed, False if it didn't exist
        """
        if entity_name in self.connections:
            self.connections.remove(entity_name)
            return True
        return False
    
    def get_stat_summary(self) -> str:
        """
        Get a formatted string summary of all stats.
        
        Returns:
            str: Formatted stat summary
        """
        return (
            f"Action: {self.action}, Speed: {self.speed}, Health: {self.health}, "
            f"Defense: {self.defense}, Range: {self.range}, Magic: {self.magic}"
        )
    
    def to_dict(self) -> dict:
        """
        Convert the entity to a dictionary for database storage.
        
        Returns:
            dict: Dictionary representation of the entity
        """
        return {
            'name': self.name,
            'description': self.description,
            'action': self.action,
            'speed': self.speed,
            'health': self.health,
            'defense': self.defense,
            'range': self.range,
            'magic': self.magic,
            'xp': self.xp,
            'lv': self.lv,
            'notes': self.notes,
            'file': self.file,
            'connections': ','.join(self.connections)  # Store as comma-separated string
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Entity':
        """
        Create an Entity from a dictionary (e.g., from database).
        
        Args:
            data (dict): Dictionary with entity data
            
        Returns:
            Entity: New Entity instance
        """
        # Handle connections - convert from comma-separated string to list
        connections_str = data.get('connections', '')
        if connections_str:
            connections = [c.strip() for c in connections_str.split(',') if c.strip()]
        else:
            connections = []
        
        return cls(
            name=data['name'],
            description=data.get('description', ''),
            action=data.get('action', 1),
            speed=data.get('speed', 1),
            health=data.get('health', 1),
            defense=data.get('defense', 1),
            range=data.get('range', 1),
            magic=data.get('magic', 1),
            xp=data.get('xp', 0),
            lv=data.get('lv', 1),
            notes=data.get('notes', ''),
            file=data.get('file', ''),
            connections=connections
        )
    
    def __str__(self) -> str:
        """
        Return a human-readable string representation of the entity.
        
        Returns:
            str: Formatted entity description
        """
        return f"{self.name} (Lv.{self.lv}) - {self.description}"


def validate_stat_rolling(stats: List[int]) -> bool:
    """
    Validate that rolled stats follow the unique number rule.
    
    According to the README: "no more than 1 stat per number, 
    i.e. only one 2, one 6, etc."
    
    Args:
        stats (List[int]): List of 6 stat values
        
    Returns:
        bool: True if valid, False otherwise
    """
    if len(stats) != 6:
        return False
    
    # Check all values are in range 1-6
    for stat in stats:
        if stat < 1 or stat > 6:
            return False
    
    # Check all values are unique (no duplicates)
    if len(set(stats)) != 6:
        return False
    
    return True


def generate_unique_stats() -> List[int]:
    """
    Generate a valid set of unique stats (1-6, no duplicates).
    
    This creates a random permutation of [1, 2, 3, 4, 5, 6].
    
    Returns:
        List[int]: List of 6 unique stat values
    """
    import random
    
    stats = [1, 2, 3, 4, 5, 6]
    random.shuffle(stats)
    return stats

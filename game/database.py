"""
game/database.py - SQLite database management for the writing game

This module handles all database operations including:
- Creating the database schema
- Saving and loading entities
- Managing game state
- Initializing with default character (Drift)

The database is stored in the /data directory as a lightweight file-based solution.
"""

import sqlite3
import os
from typing import Optional, List
from pathlib import Path

from .entity import Entity


class GameDatabase:
    """
    Database manager for the writing game.
    
    Uses SQLite for lightweight, file-based storage.
    The database file is stored in the data/ directory.
    
    Attributes:
        db_path (str): Path to the SQLite database file
        conn (sqlite3.Connection): Database connection
    """
    
    def __init__(self, db_path: str = "data/game.db"):
        """
        Initialize the database connection.
        
        Args:
            db_path (str): Path to the database file. Defaults to "data/game.db"
        """
        # Ensure the data directory exists
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        
        self.db_path = db_path
        self.conn = None
        self._connect()
    
    def _connect(self):
        """
        Establish connection to the SQLite database.
        
        Sets up row_factory for dict-like access to query results.
        """
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
    
    def create_tables(self):
        """
        Create the database schema if it doesn't exist.
        
        Creates two tables:
        1. entities - Stores all entity data (characters, places, things, events)
        2. game_state - Stores current game state information
        
        This method is idempotent (safe to call multiple times).
        """
        cursor = self.conn.cursor()
        
        # Create entities table
        # Each column corresponds to an Entity attribute
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                action INTEGER DEFAULT 1,
                speed INTEGER DEFAULT 1,
                health INTEGER DEFAULT 1,
                defense INTEGER DEFAULT 1,
                range INTEGER DEFAULT 1,
                magic INTEGER DEFAULT 1,
                xp INTEGER DEFAULT 0,
                lv INTEGER DEFAULT 1,
                notes TEXT,
                file TEXT,
                connections TEXT
            )
        ''')
        
        # Create game_state table for storing overall game progress
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_state (
                id INTEGER PRIMARY KEY CHECK (id = 1),  -- Only one row allowed
                current_character TEXT,
                last_file TEXT,
                turn_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Commit the schema changes
        self.conn.commit()
    
    def save_entity(self, entity: Entity):
        """
        Save or update an entity in the database.
        
        Uses INSERT OR REPLACE to handle both new and existing entities.
        
        Args:
            entity (Entity): The entity to save
        """
        cursor = self.conn.cursor()
        
        # Convert entity to dictionary for database insertion
        data = entity.to_dict()
        
        cursor.execute('''
            INSERT OR REPLACE INTO entities 
            (name, description, action, speed, health, defense, range, magic, 
             xp, lv, notes, file, connections)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['name'],
            data['description'],
            data['action'],
            data['speed'],
            data['health'],
            data['defense'],
            data['range'],
            data['magic'],
            data['xp'],
            data['lv'],
            data['notes'],
            data['file'],
            data['connections']
        ))
        
        self.conn.commit()
    
    def load_entity(self, name: str) -> Optional[Entity]:
        """
        Load an entity from the database by name.
        
        Args:
            name (str): Name of the entity to load
            
        Returns:
            Optional[Entity]: The loaded entity, or None if not found
        """
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT * FROM entities WHERE name = ?', (name,))
        row = cursor.fetchone()
        
        if row:
            # Convert database row to dictionary
            data = dict(row)
            return Entity.from_dict(data)
        
        return None
    
    def get_all_entities(self) -> List[Entity]:
        """
        Retrieve all entities from the database.
        
        Returns:
            List[Entity]: List of all entities
        """
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT * FROM entities')
        rows = cursor.fetchall()
        
        entities = []
        for row in rows:
            data = dict(row)
            entities.append(Entity.from_dict(data))
        
        return entities
    
    def delete_entity(self, name: str) -> bool:
        """
        Delete an entity from the database.
        
        Args:
            name (str): Name of the entity to delete
            
        Returns:
            bool: True if deleted, False if not found
        """
        cursor = self.conn.cursor()
        
        cursor.execute('DELETE FROM entities WHERE name = ?', (name,))
        self.conn.commit()
        
        return cursor.rowcount > 0
    
    def save_game_state(self, current_character: str, last_file: str = "", turn_count: int = 0):
        """
        Save the current game state.
        
        Args:
            current_character (str): Name of the current active character
            last_file (str): Last file worked on
            turn_count (int): Number of turns played
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO game_state 
            (id, current_character, last_file, turn_count, updated_at)
            VALUES (1, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (current_character, last_file, turn_count))
        
        self.conn.commit()
    
    def load_game_state(self) -> Optional[dict]:
        """
        Load the current game state.
        
        Returns:
            Optional[dict]: Dictionary with game state data, or None if no state exists
        """
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT * FROM game_state WHERE id = 1')
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        
        return None
    
    def initialize_with_drift(self):
        """
        Initialize the database with Drift, the starting character.
        
        According to the README, if no game state is found, the database
        should be created and populated with Drift.
        
        Drift is a basic starting character with balanced stats.
        """
        # Check if Drift already exists
        existing = self.load_entity("Drift")
        if existing:
            return  # Already initialized
        
        # Create Drift entity with balanced starting stats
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
        
        self.save_entity(drift)
        print("Database initialized with Drift, the starting character.")
    
    def close(self):
        """
        Close the database connection.
        
        Should be called when done with database operations.
        """
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def __enter__(self):
        """Context manager entry - enables 'with' statement usage."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures connection is closed."""
        self.close()

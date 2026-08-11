# writing-game

The player starts the writing game. A menu appears. Textual. If Textual is not installed, then a basic CLI is used.

The game state is loaded. If no game state is found, the database is created and populated with Drift, the starting character.

# entities

Entities are people, places, things, or events.

The all have:
- name
- description
- action (1-6)
- speed (1-6)  
- health (1-6)
- defense (1-6)  
- range (1-6)  
- magic (1-6)  
- xp
- lv
- notes
- file
- connections (up to six other entities, not to exceed level)  

# Starting Game play

The next time I do something like this, I'd like to have it be part of the game.

## Writing Turn

So, you have your character, either by loading or making a new one or choosing Drift. You can either roll for stats or enter them manually (no more than 1 stat per number, i.e. only one 2, one 6, etc.).  

Now, you are prompted to choose a file to work with. In this case, I would say README.md.

> Note: This game is meant to live in the same folder, I think, as the project files you are working on. It should therefore be lightweight.


## AI contributions

LLM or coding models should *never* alter the content of markdown files like this one created by the user. Create a robot-readme.md and keep track of instructions for yourself, translated from these sections.


 
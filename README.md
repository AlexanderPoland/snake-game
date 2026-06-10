# Snake Game

A full-featured Snake game implementation in Python with obstacles, difficulty levels, and score tracking.

## Features

- **Snake Movement**: Classic snake mechanics with smooth movement controls
- **Food Collection**: Eat food to grow and increase your score
- **Obstacles**: Navigate around walls and obstacles that increase difficulty
- **Score Tracking**: Track your current score and high score
- **Difficulty Levels**: Multiple difficulty levels with increasing challenges
- **Game States**: Play, pause, game over, and high score display

## Requirements

- Python 3.7+
- pygame

## Installation

```bash
pip install pygame
```

## How to Run

```bash
python snake_game.py
```

## Controls

- **Arrow Keys**: Move the snake (Up, Down, Left, Right)
- **SPACE**: Pause/Resume game
- **R**: Restart game
- **Q**: Quit game
- **D**: Cycle through difficulty levels (main menu)

## Difficulty Levels

1. **Easy**: Slower snake speed, fewer obstacles
2. **Normal**: Standard snake speed, moderate obstacles
3. **Hard**: Faster snake speed, many obstacles
4. **Extreme**: Very fast snake speed, dense obstacles

## Game Rules

- Eat food (red squares) to grow and earn points
- Avoid hitting walls, obstacles, and yourself
- Each food eaten grants 10 points
- Bonus points for survival (1 point per 10 frames)
- Game ends when you hit an obstacle or yourself
- High score is automatically saved

## Scoring

- Food eaten: +10 points
- Bonus for surviving: +1 point per 10 frames
- High score is saved automatically to `high_score.json`

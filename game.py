"""
Game mechanics and core logic for AI Snake Battle Arena
Handles snake movement, collision detection, scoring, and game state
"""

import enum
import random
from typing import List, Tuple, Optional, Dict, Set
from collections import deque
from dataclasses import dataclass
from enum import Enum
import time

# Constants
GRID_WIDTH = 30
GRID_HEIGHT = 30
INITIAL_SNAKE_LENGTH = 3
FRUIT_SPAWN_CHANCE = 0.15
BASE_GAME_SPEED = 10  # Updates per second
MAX_GAME_SPEED = 25


class Direction(Enum):
    """Snake movement directions"""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)
    NONE = (0, 0)

    @staticmethod
    def from_vector(vector: Tuple[int, int]) -> 'Direction':
        """Create Direction from a vector tuple"""
        for direction in Direction:
            if direction.value == vector:
                return direction
        return Direction.NONE


class PlayerType(Enum):
    """Type of player control"""
    HUMAN = "Human"
    AI = "AI"


class DifficultyLevel(Enum):
    """Game difficulty levels"""
    EASY = 1
    MEDIUM = 2
    HARD = 3
    EXTREME = 4


class ThinkingStyle(Enum):
    """AI thinking style"""
    AGGRESSIVE = "Aggressive"  # يهاجم ويسعى للفوز
    DEFENSIVE = "Defensive"    # يدافع عن نفسه
    BALANCED = "Balanced"      # متوازن
    CAUTIOUS = "Cautious"      # حذر جداً


class GameState(Enum):
    """Current game state"""
    MENU = "menu"
    RUNNING = "running"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    SETTINGS = "settings"


@dataclass
class GameStats:
    """Statistics for a snake"""
    score: int = 0
    length: int = INITIAL_SNAKE_LENGTH
    fruits_eaten: int = 0
    survival_time: float = 0.0
    nodes_explored: int = 0
    search_depth: int = 0
    ai_decision_time: float = 0.0
    collisions: int = 0
    death_reason: str = ""  # e.g. "opponent"


class Snake:
    """Represents a snake entity in the game"""

    def __init__(self, start_x: int, start_y: int, snake_id: int, *, facing: Direction = Direction.RIGHT):
        """
        Initialize a snake

        Args:
            start_x: Starting x position
            start_y: Starting y position
            snake_id: Unique identifier (1 or 2)
        """
        self.id = snake_id
        self.body: Deque[Tuple[int, int]] = deque()
        # Start with a valid facing direction so the first tick doesn't self-collide.
        self.direction = facing
        self.next_direction = facing
        self.is_alive = True
        self.stats = GameStats()

        # Initialize body from head to tail
        dx, dy = facing.value
        for i in range(INITIAL_SNAKE_LENGTH):
            self.body.append((start_x - dx * i, start_y - dy * i))

    def get_head(self) -> Tuple[int, int]:
        """Get head position"""
        return self.body[0] if self.body else (0, 0)

    def get_body_positions(self) -> Set[Tuple[int, int]]:
        """Get all body positions as set for fast collision detection"""
        return set(self.body)

    def move(self) -> Tuple[int, int]:
        """
        Move snake in current direction

        Returns:
            New head position
        """
        if self.direction != Direction.NONE:
            self.next_direction = self.direction

        head_x, head_y = self.get_head()
        dx, dy = self.next_direction.value

        new_head = (head_x + dx, head_y + dy)
        self.body.appendleft(new_head)

        return new_head

    def grow(self):
        """Grow snake by not removing tail"""
        self.stats.length = len(self.body)
        self.stats.score += 10

    def shrink(self):
        """Remove tail segment"""
        if len(self.body) > 1:
            self.body.pop()
            self.stats.length = len(self.body)

    def consume_tail(self):
        """Remove tail when moving (normal movement)"""
        if len(self.body) > 1:
            self.body.pop()
            self.stats.length = len(self.body)

    def reset(self, start_x: int, start_y: int, *, facing: Direction = Direction.RIGHT):
        """Reset snake to initial state"""
        self.body.clear()
        dx, dy = facing.value
        for i in range(INITIAL_SNAKE_LENGTH):
            self.body.append((start_x - dx * i, start_y - dy * i))
        self.direction = facing
        self.next_direction = facing
        self.is_alive = True
        self.stats = GameStats()


class GameEngine:
    """Main game engine handling all game logic"""

    def __init__(self, grid_width: int = GRID_WIDTH, grid_height: int = GRID_HEIGHT):
        """
        Initialize game engine

        Args:
            grid_width: Width of game grid
            grid_height: Height of game grid
        """
        self.grid_width = grid_width
        self.grid_height = grid_height

        self.snake1 = Snake(grid_width // 4, grid_height // 2, 1, facing=Direction.RIGHT)
        self.snake2 = Snake(3 * grid_width // 4, grid_height // 2, 2, facing=Direction.LEFT)

        self.fruits: Set[Tuple[int, int]] = set()
        self.game_state = GameState.RUNNING
        self.game_speed = BASE_GAME_SPEED
        self.match_time = 0.0
        self.frame_count = 0
        self.match_over = False
        self.winner: Optional[int] = None

        # Player types
        self.player1_type = PlayerType.HUMAN
        self.player2_type = PlayerType.AI

        # AI algorithm names
        self.player1_algorithm = "None"
        self.player2_algorithm = "None"

        # Difficulty levels
        self.player1_difficulty = DifficultyLevel.MEDIUM
        self.player2_difficulty = DifficultyLevel.MEDIUM

        # Thinking styles
        self.player1_thinking = ThinkingStyle.BALANCED
        self.player2_thinking = ThinkingStyle.BALANCED

        # Player control options (تحديد ما إذا كان يمكن التحكم فيهم)
        self.player1_controllable = True
        self.player2_controllable = True

        # Spawn initial fruits
        for _ in range(3):
            self._spawn_fruit()

    def _spawn_fruit(self) -> Optional[Tuple[int, int]]:
        """Spawn a fruit at a random empty location"""
        occupied = self.snake1.get_body_positions() | self.snake2.get_body_positions() | self.fruits

        for _ in range(100):  # Try up to 100 times
            x = random.randint(0, self.grid_width - 1)
            y = random.randint(0, self.grid_height - 1)
            if (x, y) not in occupied:
                self.fruits.add((x, y))
                return (x, y)

        return None

    def _check_collisions(self, snake: Snake, position: Tuple[int, int]) -> str:
        """
        Check collision at position

        Args:
            snake: Snake to check
            position: Position to check

        Returns:
            Collision type: "opponent" or "none" (walls wrap; self-collision disabled)
        """
        # No wall collisions: the arena wraps around (toroidal grid).
        # No self-collision deaths: the snake is allowed to move over itself.

        # Opponent collision
        opponent = self.snake2 if snake.id == 1 else self.snake1
        if position in opponent.get_body_positions():
            return "opponent"

        return "none"

    def update(self, delta_time: float = 0.016) -> bool:
        """
        Update game state

        Args:
            delta_time: Time since last update

        Returns:
            Whether game is still running
        """
        if self.game_state != GameState.RUNNING or self.match_over:
            return False

        self.match_time += delta_time
        self.frame_count += 1

        # Update survival times
        self.snake1.stats.survival_time = self.match_time
        self.snake2.stats.survival_time = self.match_time

        # Move snakes
        for snake in [self.snake1, self.snake2]:
            if not snake.is_alive:
                continue

            # Move snake
            new_head = snake.move()

            # Wrap-around (no walls)
            wrapped_head = (new_head[0] % self.grid_width, new_head[1] % self.grid_height)
            if wrapped_head != new_head:
                snake.body.popleft()
                snake.body.appendleft(wrapped_head)
            new_head = wrapped_head

            will_grow = new_head in self.fruits

            # Check collisions
            collision = self._check_collisions(snake, new_head)

            if collision != "none":
                snake.is_alive = False
                snake.stats.collisions += 1
                snake.stats.death_reason = collision

                # Check if match is over
                if not self.snake1.is_alive or not self.snake2.is_alive:
                    self._end_match()
                continue

            # Check fruit collision
            if will_grow:
                self.fruits.remove(new_head)
                snake.grow()
                snake.stats.fruits_eaten += 1
                self._spawn_fruit()
            else:
                snake.consume_tail()

            # Spawn new fruit randomly
            if random.random() < FRUIT_SPAWN_CHANCE:
                self._spawn_fruit()

        return not self.match_over

    def _end_match(self):
        """Determine winner and end match"""
        self.match_over = True
        self.game_state = GameState.GAME_OVER

        if self.snake1.is_alive and not self.snake2.is_alive:
            self.winner = 1
        elif self.snake2.is_alive and not self.snake1.is_alive:
            self.winner = 2
        else:
            # Both dead - highest score wins
            if self.snake1.stats.score > self.snake2.stats.score:
                self.winner = 1
            elif self.snake2.stats.score > self.snake1.stats.score:
                self.winner = 2
            else:
                # Tie
                self.winner = 0

    def set_snake_direction(self, snake_id: int, direction: Direction):
        """
        Set snake direction (prevents reversing into self)

        Args:
            snake_id: Snake identifier (1 or 2)
            direction: New direction
        """
        snake = self.snake1 if snake_id == 1 else self.snake2
        current_dx, current_dy = snake.next_direction.value
        new_dx, new_dy = direction.value

        # Prevent reversing
        if (current_dx, current_dy) != (-new_dx, -new_dy):
            snake.direction = direction

    def pause(self):
        """Pause the game"""
        if self.game_state == GameState.RUNNING:
            self.game_state = GameState.PAUSED

    def resume(self):
        """Resume the game"""
        if self.game_state == GameState.PAUSED:
            self.game_state = GameState.RUNNING

    def reset_match(self):
        """Reset the game to initial state"""
        self.snake1.reset(self.grid_width // 4, self.grid_height // 2, facing=Direction.RIGHT)
        self.snake2.reset(3 * self.grid_width // 4, self.grid_height // 2, facing=Direction.LEFT)
        self.fruits.clear()
        self.game_state = GameState.RUNNING
        self.game_speed = BASE_GAME_SPEED
        self.match_time = 0.0
        self.frame_count = 0
        self.match_over = False
        self.winner = None

        for _ in range(3):
            self._spawn_fruit()

    def increase_speed(self):
        """Increase game speed"""
        self.game_speed = min(self.game_speed + 1, MAX_GAME_SPEED)

    def set_speed(self, speed: int):
        """Set game speed"""
        self.game_speed = max(1, min(speed, MAX_GAME_SPEED))

    def get_game_info(self) -> Dict:
        """Get current game information"""
        return {
            "snake1": self.snake1,
            "snake2": self.snake2,
            "fruits": self.fruits,
            "game_state": self.game_state,
            "match_time": self.match_time,
            "game_speed": self.game_speed,
            "match_over": self.match_over,
            "winner": self.winner,
            "player1_type": self.player1_type,
            "player2_type": self.player2_type,
            "player1_algorithm": self.player1_algorithm,
            "player2_algorithm": self.player2_algorithm,
        }

    def resize_map(self, width: int, height: int):
        """Resize the game map"""
        self.grid_width = max(8, min(width, 50))
        self.grid_height = max(8, min(height, 50))
        self.reset_match()

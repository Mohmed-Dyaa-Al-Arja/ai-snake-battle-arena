"""
AI algorithms for Snake Battle Arena
Implements multiple pathfinding and decision-making algorithms
"""

import heapq
from typing import List, Tuple, Set, Optional, Dict, Callable
from collections import deque
from enum import Enum
import math
import random
import time


class AlgorithmType(Enum):
    """Available AI algorithms"""
    BFS = "BFS"
    DFS = "DFS"
    A_STAR = "A*"
    UCS = "UCS"
    GREEDY = "Greedy"
    MINIMAX = "Minimax"
    ALPHA_BETA = "Alpha-Beta"
    HILL_CLIMB = "Hill Climbing"
    GRADIENT = "Gradient"
    CUSTOM = "Custom"


class AIDecision:
    """Represents an AI decision with metrics"""

    def __init__(self):
        self.direction = None
        self.confidence = 0.0
        self.nodes_explored = 0
        self.search_depth = 0
        self.decision_time = 0.0
        self.path = []
        self.strategy = ""


class SnakeAI:
    """Main AI controller for snake movement"""

    def __init__(self, snake_id: int, grid_width: int, grid_height: int):
        """
        Initialize AI

        Args:
            snake_id: Snake identifier (1 or 2)
            grid_width: Grid width
            grid_height: Grid height
        """
        self.snake_id = snake_id
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.algorithm = AlgorithmType.A_STAR
        self.last_decision = None
        
        # Difficulty and thinking style
        self.difficulty = 1  # 1-4
        self.thinking_style = "balanced"  # aggressive, defensive, balanced, cautious

    def decide_move(
        self,
        snake_head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_head: Tuple[int, int],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
    ) -> Tuple[Tuple[int, int], AIDecision]:
        """
        Decide next move using selected algorithm

        Args:
            snake_head: Current snake head position
            snake_body: Set of snake body positions
            opponent_head: Opponent head position
            opponent_body: Set of opponent body positions
            fruits: Set of fruit positions

        Returns:
            Tuple of (direction_vector, decision_info)
        """
        start_time = time.time()
        decision = AIDecision()

        # Apply difficulty modifier (Easy=1, Medium=2, Hard=3, Extreme=4)
        search_depth_modifier = self.difficulty

        if self.algorithm == AlgorithmType.BFS:
            direction = self._bfs(snake_head, snake_body, opponent_body, fruits, decision)
        elif self.algorithm == AlgorithmType.DFS:
            direction = self._dfs(snake_head, snake_body, opponent_body, fruits, decision)
        elif self.algorithm == AlgorithmType.A_STAR:
            direction = self._a_star(snake_head, snake_body, opponent_body, fruits, decision)
        elif self.algorithm == AlgorithmType.UCS:
            direction = self._ucs(snake_head, snake_body, opponent_body, fruits, decision)
        elif self.algorithm == AlgorithmType.GREEDY:
            direction = self._greedy(snake_head, snake_body, opponent_body, fruits, decision)
        elif self.algorithm == AlgorithmType.MINIMAX:
            direction = self._minimax(
                snake_head, snake_body, opponent_head, opponent_body, fruits, decision,
                depth=1 + search_depth_modifier
            )
        elif self.algorithm == AlgorithmType.ALPHA_BETA:
            direction = self._alpha_beta(
                snake_head, snake_body, opponent_head, opponent_body, fruits, decision,
                depth=1 + search_depth_modifier
            )
        elif self.algorithm == AlgorithmType.HILL_CLIMB:
            direction = self._hill_climb(snake_head, snake_body, opponent_body, fruits, decision)
        elif self.algorithm == AlgorithmType.GRADIENT:
            direction = self._gradient_based(snake_head, snake_body, opponent_body, fruits, decision)
        else:  # CUSTOM
            direction = self._custom_strategy(
                snake_head, snake_body, opponent_head, opponent_body, fruits, decision
            )

        # Apply thinking style modifiers
        direction = self._apply_thinking_style(direction, snake_head, snake_body, opponent_body, fruits)

        decision.decision_time = time.time() - start_time
        decision.direction = direction
        self.last_decision = decision

        return direction, decision

    def _is_safe(
        self, pos: Tuple[int, int], snake_body: Set[Tuple[int, int]], opponent_body: Set[Tuple[int, int]]
    ) -> bool:
        """Check if position is safe to move to"""
        x, y = pos
        if x < 0 or x >= self.grid_width or y < 0 or y >= self.grid_height:
            return False
        if pos in snake_body:
            return False
        if pos in opponent_body:
            return False
        return True

    def _get_neighbors(self, pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Get adjacent positions"""
        x, y = pos
        neighbors = []
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            neighbors.append((x + dx, y + dy))
        return neighbors

    def _heuristic(self, pos: Tuple[int, int], target: Tuple[int, int]) -> float:
        """Manhattan distance heuristic"""
        return abs(pos[0] - target[0]) + abs(pos[1] - target[1])

    def _bfs(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """Breadth-First Search"""
        if not fruits:
            # Move away from opponent
            return self._get_safe_direction(head, snake_body, opponent_body)

        target = min(fruits, key=lambda f: self._heuristic(head, f))
        queue = deque([(head, [head])])
        visited = {head}
        nodes_explored = 0

        while queue:
            current, path = queue.popleft()
            nodes_explored += 1

            if current == target:
                decision.nodes_explored = nodes_explored
                decision.search_depth = len(path)
                decision.path = path
                decision.strategy = "Searching for fruit"

                next_pos = path[1] if len(path) > 1 else head
                return (next_pos[0] - head[0], next_pos[1] - head[1])

            for neighbor in self._get_neighbors(current):
                if neighbor not in visited and self._is_safe(neighbor, snake_body, opponent_body):
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        decision.nodes_explored = nodes_explored
        return self._get_safe_direction(head, snake_body, opponent_body)

    def _dfs(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """Depth-First Search"""
        if not fruits:
            return self._get_safe_direction(head, snake_body, opponent_body)

        target = min(fruits, key=lambda f: self._heuristic(head, f))
        stack = [(head, [head])]
        visited = {head}
        nodes_explored = 0

        while stack:
            current, path = stack.pop()
            nodes_explored += 1

            if current == target:
                decision.nodes_explored = nodes_explored
                decision.search_depth = len(path)
                decision.path = path
                decision.strategy = "DFS pathfinding"

                next_pos = path[1] if len(path) > 1 else head
                return (next_pos[0] - head[0], next_pos[1] - head[1])

            for neighbor in self._get_neighbors(current):
                if neighbor not in visited and self._is_safe(neighbor, snake_body, opponent_body):
                    visited.add(neighbor)
                    stack.append((neighbor, path + [neighbor]))

        decision.nodes_explored = nodes_explored
        return self._get_safe_direction(head, snake_body, opponent_body)

    def _a_star(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """A* Search"""
        if not fruits:
            return self._get_safe_direction(head, snake_body, opponent_body)

        target = min(fruits, key=lambda f: self._heuristic(head, f))
        open_set = [(0, head, [head])]
        visited = set()
        nodes_explored = 0

        while open_set:
            _, current, path = heapq.heappop(open_set)

            if current in visited:
                continue

            visited.add(current)
            nodes_explored += 1

            if current == target:
                decision.nodes_explored = nodes_explored
                decision.search_depth = len(path)
                decision.path = path
                decision.strategy = "A* optimal pathfinding"
                decision.confidence = 0.95

                next_pos = path[1] if len(path) > 1 else head
                return (next_pos[0] - head[0], next_pos[1] - head[1])

            for neighbor in self._get_neighbors(current):
                if neighbor not in visited and self._is_safe(neighbor, snake_body, opponent_body):
                    g = len(path)
                    h = self._heuristic(neighbor, target)
                    f = g + h
                    heapq.heappush(open_set, (f, neighbor, path + [neighbor]))

        decision.nodes_explored = nodes_explored
        return self._get_safe_direction(head, snake_body, opponent_body)

    def _ucs(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """Uniform Cost Search"""
        if not fruits:
            return self._get_safe_direction(head, snake_body, opponent_body)

        target = min(fruits, key=lambda f: self._heuristic(head, f))
        open_set = [(0, head, [head])]
        visited = set()
        nodes_explored = 0

        while open_set:
            cost, current, path = heapq.heappop(open_set)

            if current in visited:
                continue

            visited.add(current)
            nodes_explored += 1

            if current == target:
                decision.nodes_explored = nodes_explored
                decision.search_depth = len(path)
                decision.path = path
                decision.strategy = "UCS exploration"

                next_pos = path[1] if len(path) > 1 else head
                return (next_pos[0] - head[0], next_pos[1] - head[1])

            for neighbor in self._get_neighbors(current):
                if neighbor not in visited and self._is_safe(neighbor, snake_body, opponent_body):
                    heapq.heappush(open_set, (cost + 1, neighbor, path + [neighbor]))

        decision.nodes_explored = nodes_explored
        return self._get_safe_direction(head, snake_body, opponent_body)

    def _greedy(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """Greedy Best-First Search"""
        if not fruits:
            return self._get_safe_direction(head, snake_body, opponent_body)

        # Move directly toward nearest fruit
        nearest_fruit = min(fruits, key=lambda f: self._heuristic(head, f))
        direction = (
            max(-1, min(1, nearest_fruit[0] - head[0])),
            max(-1, min(1, nearest_fruit[1] - head[1])),
        )

        # Check if direction is safe
        next_pos = (head[0] + direction[0], head[1] + direction[1])
        if self._is_safe(next_pos, snake_body, opponent_body):
            decision.strategy = "Greedy direct approach"
            decision.confidence = 0.7
            return direction

        return self._get_safe_direction(head, snake_body, opponent_body)

    def _minimax(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_head: Tuple[int, int],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
        depth: int = 2,
    ) -> Tuple[int, int]:
        """Minimax with depth limit"""
        decision.strategy = "Minimax game theory"

        def evaluate(current_head, current_body, opp_head, opp_body, is_maximizing, d):
            if d == 0 or not current_body or not opp_body:
                # Heuristic: distance to nearest fruit + territory
                fruit_dist = (
                    min(self._heuristic(current_head, f) for f in fruits)
                    if fruits
                    else float("inf")
                )
                opponent_dist = self._heuristic(current_head, opp_head)
                return (100 / (fruit_dist + 1)) + (opponent_dist / 2)

            if is_maximizing:
                best = float("-inf")
                for neighbor in self._get_neighbors(current_head):
                    if self._is_safe(neighbor, current_body, opp_body):
                        new_body = current_body | {neighbor}
                        score = evaluate(neighbor, new_body, opp_head, opp_body, False, d - 1)
                        best = max(best, score)
                return best
            else:
                best = float("inf")
                for neighbor in self._get_neighbors(opp_head):
                    if self._is_safe(neighbor, opp_body, current_body):
                        new_body = opp_body | {neighbor}
                        score = evaluate(current_head, current_body, neighbor, new_body, True, d - 1)
                        best = min(best, score)
                return best

        best_move = None
        best_score = float("-inf")

        for neighbor in self._get_neighbors(head):
            if self._is_safe(neighbor, snake_body, opponent_body):
                new_body = snake_body | {neighbor}
                score = evaluate(neighbor, new_body, opponent_head, opponent_body, False, depth - 1)
                if score > best_score:
                    best_score = score
                    best_move = neighbor

        if best_move:
            return (best_move[0] - head[0], best_move[1] - head[1])

        return self._get_safe_direction(head, snake_body, opponent_body)

    def _alpha_beta(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_head: Tuple[int, int],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
        depth: int = 3,
    ) -> Tuple[int, int]:
        """Alpha-Beta Pruning"""
        decision.strategy = "Alpha-Beta pruning"

        def alphabeta(current_head, current_body, opp_head, opp_body, is_maximizing, d, alpha, beta):
            if d == 0 or not current_body or not opp_body:
                fruit_dist = (
                    min(self._heuristic(current_head, f) for f in fruits)
                    if fruits
                    else float("inf")
                )
                opponent_dist = self._heuristic(current_head, opp_head)
                return (100 / (fruit_dist + 1)) + (opponent_dist / 2)

            if is_maximizing:
                best = float("-inf")
                for neighbor in self._get_neighbors(current_head):
                    if self._is_safe(neighbor, current_body, opp_body):
                        new_body = current_body | {neighbor}
                        score = alphabeta(neighbor, new_body, opp_head, opp_body, False, d - 1, alpha, beta)
                        best = max(best, score)
                        alpha = max(alpha, best)
                        if beta <= alpha:
                            break
                return best
            else:
                best = float("inf")
                for neighbor in self._get_neighbors(opp_head):
                    if self._is_safe(neighbor, opp_body, current_body):
                        new_body = opp_body | {neighbor}
                        score = alphabeta(current_head, current_body, neighbor, new_body, True, d - 1, alpha, beta)
                        best = min(best, score)
                        beta = min(beta, best)
                        if beta <= alpha:
                            break
                return best

        best_move = None
        best_score = float("-inf")

        for neighbor in self._get_neighbors(head):
            if self._is_safe(neighbor, snake_body, opponent_body):
                new_body = snake_body | {neighbor}
                score = alphabeta(
                    neighbor, new_body, opponent_head, opponent_body, False, depth - 1, float("-inf"), float("inf")
                )
                if score > best_score:
                    best_score = score
                    best_move = neighbor

        if best_move:
            return (best_move[0] - head[0], best_move[1] - head[1])

        return self._get_safe_direction(head, snake_body, opponent_body)

    def _hill_climb(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """Hill Climbing"""
        decision.strategy = "Hill climbing optimization"

        best_move = None
        best_score = float("-inf")

        for neighbor in self._get_neighbors(head):
            if self._is_safe(neighbor, snake_body, opponent_body):
                # Score based on distance to nearest fruit
                if fruits:
                    score = -min(self._heuristic(neighbor, f) for f in fruits)
                else:
                    score = 0
                if score > best_score:
                    best_score = score
                    best_move = neighbor

        if best_move:
            return (best_move[0] - head[0], best_move[1] - head[1])

        return self._get_safe_direction(head, snake_body, opponent_body)

    def _gradient_based(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """Gradient-Based Movement"""
        decision.strategy = "Gradient-based navigation"

        if not fruits:
            return self._get_safe_direction(head, snake_body, opponent_body)

        # Calculate gradient toward all fruits
        gradient_x, gradient_y = 0.0, 0.0
        for fruit in fruits:
            dx = fruit[0] - head[0]
            dy = fruit[1] - head[1]
            dist = max(1, (dx**2 + dy**2) ** 0.5)
            gradient_x += dx / dist
            gradient_y += dy / dist

        # Normalize to direction
        if gradient_x != 0 or gradient_y != 0:
            direction = (
                max(-1, min(1, int(gradient_x))),
                max(-1, min(1, int(gradient_y))),
            )
        else:
            direction = (0, 0)

        next_pos = (head[0] + direction[0], head[1] + direction[1])
        if self._is_safe(next_pos, snake_body, opponent_body):
            return direction

        return self._get_safe_direction(head, snake_body, opponent_body)

    def _custom_strategy(
        self,
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_head: Tuple[int, int],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
        decision: AIDecision,
    ) -> Tuple[int, int]:
        """Custom Strategic AI"""
        decision.strategy = "Hybrid strategic approach"

        # Priority 1: Avoid immediate danger
        safe_moves = []
        for neighbor in self._get_neighbors(head):
            if self._is_safe(neighbor, snake_body, opponent_body):
                safe_moves.append(neighbor)

        if not safe_moves:
            return self._get_safe_direction(head, snake_body, opponent_body)

        # Priority 2: Move toward fruits if close
        if fruits:
            nearest_fruit = min(fruits, key=lambda f: self._heuristic(head, f))
            best_move = min(safe_moves, key=lambda m: self._heuristic(m, nearest_fruit))
            return (best_move[0] - head[0], best_move[1] - head[1])

        # Priority 3: Maintain distance from opponent
        best_move = max(safe_moves, key=lambda m: self._heuristic(m, opponent_head))
        return (best_move[0] - head[0], best_move[1] - head[1])

    def _get_safe_direction(
        self, head: Tuple[int, int], snake_body: Set[Tuple[int, int]], opponent_body: Set[Tuple[int, int]]
    ) -> Tuple[int, int]:
        """Get a safe random direction"""
        safe_moves = []
        for neighbor in self._get_neighbors(head):
            if self._is_safe(neighbor, snake_body, opponent_body):
                safe_moves.append((neighbor[0] - head[0], neighbor[1] - head[1]))

        return random.choice(safe_moves) if safe_moves else (0, 0)

    def _apply_thinking_style(
        self,
        direction: Tuple[int, int],
        head: Tuple[int, int],
        snake_body: Set[Tuple[int, int]],
        opponent_body: Set[Tuple[int, int]],
        fruits: Set[Tuple[int, int]],
    ) -> Tuple[int, int]:
        """
        Apply thinking style modifiers to direction
        
        Styles:
        - aggressive: تجاهل الخطر قليلاً، اركض نحو الثمار والخصم
        - defensive: تجنب الخصم بشدة
        - balanced: توازن بين الهجوم والدفاع
        - cautious: تجنب جميع المخاطر
        """
        if self.thinking_style.lower() == "aggressive":
            # Aggressive: prefer closer fruits, less concern about opponent
            return direction
        
        elif self.thinking_style.lower() == "defensive":
            # Defensive: avoid opponent at all costs
            next_pos = (head[0] + direction[0], head[1] + direction[1])
            opponent_dist = self._heuristic(next_pos, min(opponent_body, key=lambda p: self._heuristic(next_pos, p)) if opponent_body else (head[0], head[1]))
            
            # If too close to opponent, change direction
            if opponent_dist < 4:
                return self._get_safe_direction(head, snake_body, opponent_body)
            return direction
        
        elif self.thinking_style.lower() == "cautious":
            # Cautious: look ahead and avoid danger
            next_pos = (head[0] + direction[0], head[1] + direction[1])
            
            # Check if next move is safe
            if not self._is_safe(next_pos, snake_body, opponent_body):
                return self._get_safe_direction(head, snake_body, opponent_body)
            
            # Check move after next
            second_next = (next_pos[0] + direction[0], next_pos[1] + direction[1])
            if not self._is_safe(second_next, snake_body | {next_pos}, opponent_body):
                return self._get_safe_direction(head, snake_body, opponent_body)
            
            return direction
        
        else:  # balanced (default)
            return direction

# agent.py

import random

import heapq
from collections import deque

class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

class SimpleReflexAgent:

    def sense_and_act(self, percept: dict) -> str:
        
        if percept.get('food_here'):
            return 'Up'       
        if percept.get('wall_ahead'):
            return 'Left'    
        if percept.get('toxin_here'):
            return 'Down'
        if percept.get('opponent_nearby'):
            return 'Right'
        if percept.get('food_remaining'):
            return 'Up'
        if percept.get('collision'):
            return 'Down'
        return 'Up'       

class ModelBasedAgent:

    def __init__(self):

        self.visited_cells = set()
        self.x, self.y = 0, 0
        self.path=[]

    def sense_and_act(self, percept):

        here = (self.x, self.y)
        self.visited_cells.add((self.x, self.y))

        moves ={

            'Up': (self.x, self.y + 1),
            'Down': (self.x, self.y - 1),
            'Left': (self.x - 1, self.y),
            'Right': (self.x + 1, self.y),
        }

        action_to ={cell:action for  action, cell in moves.items()}

        candidates = ['Up', 'Down', 'Left', 'Right']

        if percept.get('wall_up') or percept.get('toxin_up')  or percept.get('opponent_up'):
            candidates.remove('Up')
        if percept.get('wall_down') or percept.get('toxin_down') or percept.get('opponent_down'):
            candidates.remove('Down')
        if percept.get('wall_left') or percept.get('toxin_left') or percept.get('opponent_left'):
            candidates.remove('Left')
        if percept.get('wall_right') or percept.get('toxin_right') or percept.get('opponent_right'):
            candidates.remove('Right')
        
        if percept.get('opponent_nearby') and candidates:
            if percept.get('opponent_up') and 'Down' in candidates:
                action = 'Down'
            elif percept.get('opponent_down') and 'Up' in candidates:
                action = 'Up'
            elif percept.get('opponent_left') and 'Right' in candidates:
                action = 'Right'
            elif percept.get('opponent_right') and 'Left' in candidates:
                action = 'Left'
            else:
                action = candidates[0]
            self.apply_move(action)
            return action

        ## find a new cell to visit
        for action in candidates:
            next_cell = moves[action]
            if next_cell not in self.visited_cells:
                self.path.append(here)
                self.apply_move(action)
                return action

        ## if no new cell to visit, backtrack
        if self.path:
            prev = self.path.pop()
            action = action_to[prev]
            if action is not None:
                self.apply_move(action)
                return action

        ## nowhere to go

        action = candidates[0] if candidates else 'Up'
        self.apply_move(action)
        return action
       
    def apply_move(self, action):

        if action == 'Up':
            self.y += 1
        elif action == 'Down':
            self.y -= 1
        elif action == 'Left':
            self.x -= 1
        elif action == 'Right':
            self.x += 1
        self.visited_cells.add((self.x, self.y))

class SearchAgent:

    def __init__(self):
        self.plan=[]
        self.active_algo='BFS'

    def sense_and_act(self, percept):
        if not self.plan:
            start = tuple(percept['agent_pos'])
            food = list(percept.get("all_food",[]))

            if food:
                goal = min(food, key=lambda f: abs(f[0]-start[0]) + abs(f[1]-start[1]))
                walls = percept['walls']
                grid_size = percept['grid_size']
                if self.active_algo == 'BFS':
                    self.plan = self.bfs_search(start, goal, walls, grid_size)
                elif self.active_algo == 'DFS':
                    self.plan = self.dfs_search(start, goal, walls, grid_size)
                elif self.active_algo == 'UCS':
                    self.plan = self.ucs_search(start, goal, walls, grid_size)            
            if not self.plan:
                return 'Up'

        return self.plan.pop(0)

   
    def bfs_search(self, start, goal, walls, grid_size):
        width, height = grid_size
        walls= set(walls)

        if start == goal:
            return []

        queue = deque([(start, [])])
        visited = {start}

        while queue:
            (x,y), path = queue.popleft()

            for action, (dx, dy) in [
                ('Up', (0, 1)),
                ('Down', (0, -1)),
                ('Left', (-1, 0)),
                ('Right', (1, 0)),
            ]:
                nx, ny = x + dx, y + dy
                next_pos = (nx, ny)

                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                if next_pos in walls or next_pos in visited:
                    continue

                new_path = path + [action]
                if next_pos == goal:
                    return new_path

                visited.add(next_pos)
                queue.append((next_pos, new_path))

        return []



    def dfs_search(self, start, goal, walls, grid_size):
        width, height = grid_size
        walls= set(walls)

        if start == goal:
            return []

        stack = [(start, [])]
        visited = {start}

        while stack:
            (x,y), path = stack.pop()

            for action, (dx, dy) in [
                ('Up', (0, 1)),
                ('Down', (0, -1)),
                ('Left', (-1, 0)),
                ('Right', (1, 0)),
            ]:
                nx, ny = x + dx, y + dy
                next_pos = (nx, ny)

                if not (0 <= nx < width and 0 <= ny < height):
                    continue 
                if next_pos in walls or next_pos in visited:
                    continue

                new_path = path + [action]
                if next_pos == goal:
                    return new_path

                visited.add(next_pos)
                stack.append((next_pos, new_path))

        return []
    
    def ucs_search(self, start, goal, walls, grid_size):
        width, height = grid_size
        walls= set(walls)

        if start == goal:
            return []

        frontier = [(0, start, [])]
        visited = {start}

        while frontier:
            cost, (x,y), path = heapq.heappop(frontier)
            if (x,y) == goal:           
                return path
            for action, (dx, dy) in [
                ('Up', (0, 1)),
                ('Down', (0, -1)),
                ('Left', (-1, 0)),
                ('Right', (1, 0)),
            ]:
                nx, ny = x + dx, y + dy
                next_pos = (nx, ny)
                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                if next_pos in walls or next_pos in visited:
                    continue
                new_cost = cost + 1
                heapq.heappush(frontier, (new_cost, next_pos, path + [action]))
                visited.add(next_pos)

        return []
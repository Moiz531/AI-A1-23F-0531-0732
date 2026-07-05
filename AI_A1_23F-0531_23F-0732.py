import pygame
import sys
from collections import deque
import heapq

ROWS = 20
COLS = 20
CELL_SIZE = 30

WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
GRAY = (180, 180, 180)
LIGHTBLUE = (150, 150, 255)
BLUE = (0, 0, 255)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Pathfinder")
clock = pygame.time.Clock()

start = (0, 0)
target = (19, 19)


def makegrid_open():

    g = [[0 for c in range(COLS)] for r in range(ROWS)]
    return g


def makegrid_blocked():

    g = [[0 for c in range(COLS)] for r in range(ROWS)]
    for r in range(0, 19):
        g[r][10] = 1
    return g


def makegrid_cross():

    g = [[0 for c in range(COLS)] for r in range(ROWS)]
    for i in range(2, 18):
        g[10][i] = 1
        g[11][i] = 1
        g[i][9] = 1
        g[i][10] = 1
    return g


MAZE = "cross"

if MAZE == "open":
    grid = makegrid_open()
elif MAZE == "blocked":
    grid = makegrid_blocked()
else:
    grid = makegrid_cross()

directions = [(-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (-1, -1), (1, -1), (-1, 1)]


def draw_grid(path):
    for row in range(ROWS):
        for col in range(COLS):
            rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if (row, col) == start:
                color = GREEN
            elif (row, col) == target:
                color = RED
            elif (row, col) in path:
                color = BLUE
            elif grid[row][col] == 1:
                color = BLACK
            else:
                color = WHITE
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GRAY, rect, 1)


def checkquit():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()


def showvisited(node):
    if node != start and node != target:
        rect = pygame.Rect(node[1] * CELL_SIZE, node[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, LIGHTBLUE, rect)
        pygame.display.flip()
        pygame.time.delay(60)


def rebuildpath(cameFrom, node):
    path = []
    while node:
        path.append(node)
        node = cameFrom[node]
    path.reverse()
    return path


def validmove(r, c):
    return 0 <= r < ROWS and 0 <= c < COLS and grid[r][c] == 0


def bfs(start, target):
    queue = deque([start])
    cameFrom = {start: None}

    while queue:
        checkquit()
        current = queue.popleft()
        showvisited(current)

        if current == target:
            return rebuildpath(cameFrom, current)

        row, col = current
        for dr, dc in directions:
            r, c = row + dr, col + dc
            if validmove(r, c) and (r, c) not in cameFrom:
                cameFrom[(r, c)] = current
                queue.append((r, c))

    return None


def ucs(start, target):
    pq = [(0, start)]
    cameFrom = {start: None}
    gcost = {start: 0}

    while pq:
        checkquit()
        g, current = heapq.heappop(pq)
        showvisited(current)

        if current == target:
            return rebuildpath(cameFrom, current)

        row, col = current
        for dr, dc in directions:
            r, c = row + dr, col + dc
            if validmove(r, c):
                newg = g + 1
                if (r, c) not in gcost or newg < gcost[(r, c)]:
                    gcost[(r, c)] = newg
                    cameFrom[(r, c)] = current
                    heapq.heappush(pq, (newg, (r, c)))

    return None


def heuristic(node, target):
    r, c = node
    tr, tc = target
    return abs(r - tr) + abs(c - tc)


def astar(start, target):
    pq = [(heuristic(start, target), 0, start)]
    cameFrom = {start: None}
    gcost = {start: 0}

    while pq:
        checkquit()
        f, g, current = heapq.heappop(pq)
        showvisited(current)

        if current == target:
            return rebuildpath(cameFrom, current)

        row, col = current
        for dr, dc in directions:
            r, c = row + dr, col + dc
            if validmove(r, c):
                newg = g + 1
                if (r, c) not in gcost or newg < gcost[(r, c)]:
                    gcost[(r, c)] = newg
                    cameFrom[(r, c)] = current
                    newf = newg + heuristic((r, c), target)
                    heapq.heappush(pq, (newf, newg, (r, c)))

    return None


running = True
path_found = False
path = []

while running:
    checkquit()

    screen.fill(WHITE)
    draw_grid(path)
    pygame.display.flip()
    clock.tick(60)

    if not path_found:
        path = astar(start, target)
        #path = ucs(start, target)
        #path = bfs(start, target)

        path_found = True

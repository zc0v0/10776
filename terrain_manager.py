from config import (
    TILE_SIZE, TERRAIN_GROUND, TERRAIN_ICE, TERRAIN_WATER, TERRAIN_WALL,
    TERRAIN_COLORS, BULLET_ICE_MELT_RADIUS
)
import pygame


class TerrainManager:
    def __init__(self, initial_terrain):
        self.terrain = initial_terrain
        self.cols = len(initial_terrain[0]) if initial_terrain else 0
        self.rows = len(initial_terrain)
    
    def melt_ice(self, row, col):
        for dr in range(-BULLET_ICE_MELT_RADIUS, BULLET_ICE_MELT_RADIUS + 1):
            for dc in range(-BULLET_ICE_MELT_RADIUS, BULLET_ICE_MELT_RADIUS + 1):
                r = row + dr
                c = col + dc
                if 0 <= r < self.rows and 0 <= c < self.cols:
                    if self.terrain[r][c] == TERRAIN_ICE:
                        self.terrain[r][c] = TERRAIN_WATER
    
    def get_terrain_at(self, x, y):
        col = int(x) // TILE_SIZE
        row = int(y) // TILE_SIZE
        
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.terrain[row][col]
        return TERRAIN_GROUND
    
    def is_passable(self, x, y):
        terrain_type = self.get_terrain_at(x, y)
        return terrain_type != TERRAIN_WALL
    
    def draw(self, screen):
        for row in range(self.rows):
            for col in range(self.cols):
                terrain_type = self.terrain[row][col]
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                
                color = TERRAIN_COLORS.get(terrain_type, TERRAIN_COLORS[TERRAIN_GROUND])
                pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))
                
                if terrain_type == TERRAIN_WATER:
                    pygame.draw.rect(screen, (0, 100, 200), (x + 2, y + 2, TILE_SIZE - 4, TILE_SIZE - 4), 1)
                elif terrain_type == TERRAIN_ICE:
                    pygame.draw.rect(screen, (255, 255, 255), (x + 5, y + 5, TILE_SIZE - 10, TILE_SIZE - 10), 1)
                elif terrain_type == TERRAIN_WALL:
                    pygame.draw.rect(screen, (80, 80, 80), (x + 3, y + 3, TILE_SIZE - 6, TILE_SIZE - 6), 2)

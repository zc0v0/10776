import pygame
import math
from config import (
    BULLET_SPEED, BULLET_DAMAGE, BULLET_ICE_MELT_RADIUS,
    TILE_SIZE, TERRAIN_ICE, TERRAIN_GROUND, TERRAIN_WALL, TERRAIN_WATER,
    YELLOW
)


class Bullet:
    def __init__(self, x, y, angle, is_player_bullet=True):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = BULLET_SPEED
        self.radius = 5
        self.is_player_bullet = is_player_bullet
        self.is_active = True
        self.damage = BULLET_DAMAGE
    
    def update(self):
        if not self.is_active:
            return
        
        radians = math.radians(self.angle)
        self.x += math.cos(radians) * self.speed
        self.y -= math.sin(radians) * self.speed
        
        if self.x < 0 or self.x > 800 or self.y < 0 or self.y > 600:
            self.is_active = False
    
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)
    
    def check_terrain_collision(self, terrain):
        cols = len(terrain[0]) if terrain else 0
        rows = len(terrain)
        
        bullet_rect = self.get_rect()
        
        for row in range(rows):
            for col in range(cols):
                terrain_type = terrain[row][col]
                tile_x = col * TILE_SIZE
                tile_y = row * TILE_SIZE
                tile_rect = pygame.Rect(tile_x, tile_y, TILE_SIZE, TILE_SIZE)
                
                if bullet_rect.colliderect(tile_rect):
                    if terrain_type == TERRAIN_WALL:
                        self.is_active = False
                        return None, None
                    elif terrain_type == TERRAIN_ICE:
                        self.is_active = False
                        return row, col
        
        return None, None
    
    def draw(self, screen):
        if not self.is_active:
            return
        
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, (255, 200, 0), (int(self.x), int(self.y)), self.radius - 2)

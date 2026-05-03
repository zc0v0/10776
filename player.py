import pygame
import math
import os
from config import (
    PLAYER_SPEED, PLAYER_WATER_SPEED, 
    PLAYER_START_HEAT, PLAYER_MAX_HEAT, PLAYER_EXPLOSION_HEAT,
    PLAYER_HEAT_FROM_MOVE, PLAYER_HEAT_FROM_SHOOT,
    PLAYER_HEAT_DECAY, PLAYER_WATER_COOLING,
    TILE_SIZE, TERRAIN_WATER, TERRAIN_WALL, TERRAIN_ICE,
    GREEN, BLACK
)


def get_chinese_font_for_player(size):
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except:
                continue
    
    try:
        return pygame.font.SysFont("microsoftyahei", size)
    except:
        try:
            return pygame.font.SysFont("simhei", size)
        except:
            return pygame.font.Font(None, size)


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.angle = 90
        self.speed = PLAYER_SPEED
        self.heat = PLAYER_START_HEAT
        self.max_heat = PLAYER_MAX_HEAT
        self.explosion_heat = PLAYER_EXPLOSION_HEAT
        self.is_dead = False
        self.last_shoot_time = 0
        self.shoot_cooldown = 300
        self.is_in_water = False
        self.is_on_ice = False
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width//2, self.y - self.height//2, 
                          self.width, self.height)
    
    def check_terrain(self, terrain):
        cols = len(terrain[0]) if terrain else 0
        rows = len(terrain)
        
        center_col = int(self.x) // TILE_SIZE
        center_row = int(self.y) // TILE_SIZE
        
        self.is_in_water = False
        self.is_on_ice = False
        
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                col = center_col + dc
                row = center_row + dr
                if 0 <= row < rows and 0 <= col < cols:
                    terrain_type = terrain[row][col]
                    tile_x = col * TILE_SIZE
                    tile_y = row * TILE_SIZE
                    tile_rect = pygame.Rect(tile_x, tile_y, TILE_SIZE, TILE_SIZE)
                    
                    if self.get_rect().colliderect(tile_rect):
                        if terrain_type == TERRAIN_WATER:
                            self.is_in_water = True
                        elif terrain_type == TERRAIN_ICE:
                            self.is_on_ice = True
    
    def update_heat(self, dt):
        if self.is_in_water:
            self.heat = max(0, self.heat - PLAYER_WATER_COOLING * dt / 16.67)
        else:
            self.heat = max(0, self.heat - PLAYER_HEAT_DECAY * dt / 16.67)
        
        if self.heat >= self.explosion_heat:
            self.is_dead = True
    
    def add_heat_from_move(self):
        if not self.is_in_water:
            self.heat += PLAYER_HEAT_FROM_MOVE
    
    def add_heat_from_shoot(self):
        self.heat += PLAYER_HEAT_FROM_SHOOT
    
    def can_shoot(self, current_time):
        return current_time - self.last_shoot_time >= self.shoot_cooldown and not self.is_dead
    
    def shoot(self, current_time):
        if self.can_shoot(current_time):
            self.last_shoot_time = current_time
            self.add_heat_from_shoot()
            
            radians = math.radians(self.angle)
            bullet_x = self.x + math.cos(radians) * 20
            bullet_y = self.y - math.sin(radians) * 20
            
            return bullet_x, bullet_y, self.angle
        return None
    
    def move(self, keys, terrain, dt):
        if self.is_dead:
            return
        
        original_x = self.x
        original_y = self.y
        
        current_speed = PLAYER_WATER_SPEED if self.is_in_water else PLAYER_SPEED
        
        dx = 0
        dy = 0
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dx += math.cos(math.radians(self.angle)) * current_speed
            dy -= math.sin(math.radians(self.angle)) * current_speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dx -= math.cos(math.radians(self.angle)) * current_speed * 0.5
            dy += math.sin(math.radians(self.angle)) * current_speed * 0.5
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.angle += 3
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.angle -= 3
        
        self.x += dx
        self.y += dy
        
        if self.check_collision(terrain):
            self.x = original_x
            self.y = original_y
        else:
            if dx != 0 or dy != 0:
                self.add_heat_from_move()
        
        self.x = max(self.width//2, min(self.x, 800 - self.width//2))
        self.y = max(self.height//2, min(self.y, 600 - self.height//2))
        
        self.check_terrain(terrain)
    
    def check_collision(self, terrain):
        cols = len(terrain[0]) if terrain else 0
        rows = len(terrain)
        
        player_rect = self.get_rect()
        
        for row in range(rows):
            for col in range(cols):
                terrain_type = terrain[row][col]
                if terrain_type == TERRAIN_WALL:
                    tile_x = col * TILE_SIZE
                    tile_y = row * TILE_SIZE
                    tile_rect = pygame.Rect(tile_x, tile_y, TILE_SIZE, TILE_SIZE)
                    if player_rect.colliderect(tile_rect):
                        return True
        return False
    
    def draw(self, screen):
        if self.is_dead:
            return
        
        surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(surface, GREEN, (0, 0, self.width, self.height), border_radius=5)
        pygame.draw.rect(surface, BLACK, (0, 0, self.width, self.height), 2, border_radius=5)
        
        pygame.draw.rect(surface, BLACK, (self.width//2 - 3, -5, 6, self.height//2 + 5))
        
        rotated_surface = pygame.transform.rotate(surface, self.angle - 90)
        new_rect = rotated_surface.get_rect(center=(self.x, self.y))
        
        screen.blit(rotated_surface, new_rect.topleft)
    
    def draw_heat_bar(self, screen):
        from config import HEAT_BAR_WIDTH, HEAT_BAR_HEIGHT, HEAT_BAR_X, HEAT_BAR_Y, RED, ORANGE, YELLOW, WHITE
        
        pygame.draw.rect(screen, WHITE, 
                        (HEAT_BAR_X, HEAT_BAR_Y, HEAT_BAR_WIDTH, HEAT_BAR_HEIGHT), 2)
        
        heat_ratio = min(self.heat / self.max_heat, 1.0)
        fill_width = int(heat_ratio * (HEAT_BAR_WIDTH - 4))
        
        if heat_ratio < 0.5:
            color = YELLOW
        elif heat_ratio < 0.8:
            color = ORANGE
        else:
            color = RED
        
        if fill_width > 0:
            pygame.draw.rect(screen, color,
                            (HEAT_BAR_X + 2, HEAT_BAR_Y + 2, fill_width, HEAT_BAR_HEIGHT - 4))
        
        font = get_chinese_font_for_player(24)
        status_text = ""
        if self.is_in_water:
            status_text = "冷却中..."
        elif self.is_on_ice:
            status_text = "冰川地形"
        
        if status_text:
            text_surface = font.render(status_text, True, WHITE)
            screen.blit(text_surface, (HEAT_BAR_X, HEAT_BAR_Y + HEAT_BAR_HEIGHT + 8))
        
        heat_text = font.render(f"热量: {int(self.heat)}%", True, WHITE)
        screen.blit(heat_text, (HEAT_BAR_X + HEAT_BAR_WIDTH + 15, HEAT_BAR_Y + 2))

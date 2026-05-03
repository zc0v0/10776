import pygame
import math
import random
from config import (
    ENEMY_SPEED, ENEMY_MAX_HEAT, ENEMY_SHOOT_INTERVAL, ENEMY_HEAT_FROM_SHOOT,
    PLAYER_HEAT_DECAY, PLAYER_WATER_COOLING,
    TILE_SIZE, TERRAIN_WATER, TERRAIN_WALL, TERRAIN_ICE,
    RED, BLACK
)


class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.angle = 270
        self.speed = ENEMY_SPEED
        self.heat = 0
        self.max_heat = ENEMY_MAX_HEAT
        self.explosion_heat = 100
        self.is_dead = False
        self.last_shoot_time = 0
        self.shoot_interval = ENEMY_SHOOT_INTERVAL
        self.is_in_water = False
        self.is_on_ice = False
        
        self.ai_change_direction_time = 0
        self.ai_direction = random.choice([0, 1, 2, 3])
        self.ai_move_timer = 0
        self.target_angle = self.angle
    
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
    
    def add_heat_from_shoot(self):
        self.heat += ENEMY_HEAT_FROM_SHOOT
    
    def can_shoot(self, current_time):
        return (current_time - self.last_shoot_time >= self.shoot_interval and 
                not self.is_dead and self.heat + ENEMY_HEAT_FROM_SHOOT < self.explosion_heat)
    
    def shoot(self, current_time, player_pos):
        if self.can_shoot(current_time):
            dx = player_pos[0] - self.x
            dy = player_pos[1] - self.y
            
            self.angle = math.degrees(math.atan2(-dy, dx))
            
            self.last_shoot_time = current_time
            self.add_heat_from_shoot()
            
            radians = math.radians(self.angle)
            bullet_x = self.x + math.cos(radians) * 20
            bullet_y = self.y - math.sin(radians) * 20
            
            return bullet_x, bullet_y, self.angle
        return None
    
    def ai_update(self, player_pos, terrain, current_time, dt):
        if self.is_dead:
            return
        
        original_x = self.x
        original_y = self.y
        
        current_speed = 1 if self.is_in_water else self.speed
        
        dx = player_pos[0] - self.x
        dy = player_pos[1] - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        self.ai_move_timer += dt
        
        if self.ai_move_timer > 2000:
            self.ai_move_timer = 0
            self.ai_direction = random.choice([0, 1, 2, 3, 4])
        
        move_x = 0
        move_y = 0
        
        if self.is_in_water:
            target_angle = math.degrees(math.atan2(-dy, dx))
            angle_diff = target_angle - self.angle
            while angle_diff > 180:
                angle_diff -= 360
            while angle_diff < -180:
                angle_diff += 360
            
            if abs(angle_diff) > 2:
                if angle_diff > 0:
                    self.angle += min(2, abs(angle_diff))
                else:
                    self.angle -= min(2, abs(angle_diff))
        elif distance > 200:
            if dx != 0 or dy != 0:
                move_x = (dx / distance) * current_speed
                move_y = (dy / distance) * current_speed
                
                target_angle = math.degrees(math.atan2(-dy, dx))
                angle_diff = target_angle - self.angle
                while angle_diff > 180:
                    angle_diff -= 360
                while angle_diff < -180:
                    angle_diff += 360
                
                if abs(angle_diff) > 2:
                    if angle_diff > 0:
                        self.angle += min(3, abs(angle_diff))
                    else:
                        self.angle -= min(3, abs(angle_diff))
        elif distance < 100:
            if dx != 0 or dy != 0:
                move_x = -(dx / distance) * current_speed
                move_y = -(dy / distance) * current_speed
        else:
            if self.ai_direction == 0:
                move_x = current_speed
            elif self.ai_direction == 1:
                move_x = -current_speed
            elif self.ai_direction == 2:
                move_y = current_speed
            elif self.ai_direction == 3:
                move_y = -current_speed
        
        self.x += move_x
        self.y += move_y
        
        if self.check_collision(terrain):
            self.x = original_x
            self.y = original_y
            self.ai_direction = random.choice([0, 1, 2, 3, 4])
        
        self.x = max(self.width//2, min(self.x, 800 - self.width//2))
        self.y = max(self.height//2, min(self.y, 600 - self.height//2))
        
        self.check_terrain(terrain)
    
    def check_collision(self, terrain):
        cols = len(terrain[0]) if terrain else 0
        rows = len(terrain)
        
        enemy_rect = self.get_rect()
        
        for row in range(rows):
            for col in range(cols):
                terrain_type = terrain[row][col]
                if terrain_type == TERRAIN_WALL:
                    tile_x = col * TILE_SIZE
                    tile_y = row * TILE_SIZE
                    tile_rect = pygame.Rect(tile_x, tile_y, TILE_SIZE, TILE_SIZE)
                    if enemy_rect.colliderect(tile_rect):
                        return True
        return False
    
    def draw(self, screen):
        if self.is_dead:
            return
        
        surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(surface, RED, (0, 0, self.width, self.height), border_radius=5)
        pygame.draw.rect(surface, BLACK, (0, 0, self.width, self.height), 2, border_radius=5)
        
        pygame.draw.rect(surface, BLACK, (self.width//2 - 3, -5, 6, self.height//2 + 5))
        
        rotated_surface = pygame.transform.rotate(surface, self.angle - 90)
        new_rect = rotated_surface.get_rect(center=(self.x, self.y))
        
        screen.blit(rotated_surface, new_rect.topleft)
    
    def draw_heat_bar(self, screen):
        from config import WHITE, YELLOW, ORANGE, RED
        
        bar_width = 50
        bar_height = 6
        bar_x = self.x - bar_width // 2
        bar_y = self.y - self.height // 2 - 15
        
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)
        
        heat_ratio = min(self.heat / self.max_heat, 1.0)
        fill_width = int(heat_ratio * (bar_width - 2))
        
        if heat_ratio < 0.5:
            color = YELLOW
        elif heat_ratio < 0.8:
            color = ORANGE
        else:
            color = RED
        
        if fill_width > 0:
            pygame.draw.rect(screen, color, (bar_x + 1, bar_y + 1, fill_width, bar_height - 2))

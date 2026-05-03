import pygame
import sys
import os
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    STATE_MENU, STATE_PLAYING, STATE_GAME_OVER, STATE_WIN,
    create_initial_terrain,
    WHITE, BLACK, RED, GREEN, BLUE, YELLOW, ORANGE
)
from player import Player
from enemy import Enemy
from bullet import Bullet
from terrain_manager import TerrainManager
from explosion import Explosion


def get_chinese_font(size):
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/STKAITI.TTF",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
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


class Game:
    def __init__(self):
        pygame.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("热量管理坦克大战")
        
        self.clock = pygame.time.Clock()
        self.font_large = get_chinese_font(64)
        self.font_medium = get_chinese_font(40)
        self.font_small = get_chinese_font(26)
        self.font_tiny = get_chinese_font(20)
        
        self.state = STATE_MENU
        self.running = True
        
        self.player = None
        self.enemies = []
        self.bullets = []
        self.explosions = []
        self.terrain_manager = None
        
        self.score = 0
        self.enemies_killed = 0
        self.total_enemies = 3
    
    def reset_game(self):
        initial_terrain = create_initial_terrain()
        self.terrain_manager = TerrainManager(initial_terrain)
        
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80)
        
        self.enemies = [
            Enemy(100, 100),
            Enemy(SCREEN_WIDTH - 100, 100),
            Enemy(SCREEN_WIDTH // 2, 80)
        ]
        self.total_enemies = len(self.enemies)
        
        self.bullets = []
        self.explosions = []
        self.score = 0
        self.enemies_killed = 0
    
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)
            current_time = pygame.time.get_ticks()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and self.state == STATE_MENU:
                        self.reset_game()
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_SPACE and self.state == STATE_PLAYING:
                        self.player_shoot(current_time)
                    elif event.key in (pygame.K_r, pygame.K_R) and (self.state == STATE_GAME_OVER or self.state == STATE_WIN):
                        self.state = STATE_MENU
            
            if self.state == STATE_MENU:
                self.draw_menu()
            elif self.state == STATE_PLAYING:
                self.update(dt, current_time)
                self.draw()
            elif self.state == STATE_GAME_OVER:
                self.draw_game_over()
            elif self.state == STATE_WIN:
                self.draw_win()
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()
    
    def player_shoot(self, current_time):
        if self.player and not self.player.is_dead:
            shoot_result = self.player.shoot(current_time)
            if shoot_result:
                bullet_x, bullet_y, angle = shoot_result
                bullet = Bullet(bullet_x, bullet_y, angle, is_player_bullet=True)
                self.bullets.append(bullet)
    
    def enemy_shoot(self, enemy, current_time):
        if self.player:
            shoot_result = enemy.shoot(current_time, (self.player.x, self.player.y))
            if shoot_result:
                bullet_x, bullet_y, angle = shoot_result
                bullet = Bullet(bullet_x, bullet_y, angle, is_player_bullet=False)
                self.bullets.append(bullet)
    
    def update(self, dt, current_time):
        keys = pygame.key.get_pressed()
        
        if self.player and not self.player.is_dead:
            self.player.move(keys, self.terrain_manager.terrain, dt)
            self.player.update_heat(dt)
        
        for enemy in self.enemies:
            if not enemy.is_dead:
                if self.player and not self.player.is_dead:
                    enemy.ai_update((self.player.x, self.player.y), 
                                   self.terrain_manager.terrain, current_time, dt)
                enemy.update_heat(dt)
                self.enemy_shoot(enemy, current_time)
        
        for bullet in self.bullets:
            bullet.update()
            
            if bullet.is_active:
                ice_row, ice_col = bullet.check_terrain_collision(self.terrain_manager.terrain)
                if ice_row is not None and ice_col is not None:
                    self.terrain_manager.melt_ice(ice_row, ice_col)
                    self.explosions.append(Explosion(bullet.x, bullet.y, is_large=False))
        
        self.bullets = [b for b in self.bullets if b.is_active]
        
        self.check_bullet_collisions()
        
        self.explosions = [e for e in self.explosions if e.update()]
        
        if self.player and self.player.is_dead:
            self.state = STATE_GAME_OVER
        
        alive_enemies = [e for e in self.enemies if not e.is_dead]
        if len(alive_enemies) == 0 and self.player and not self.player.is_dead:
            self.state = STATE_WIN
    
    def check_bullet_collisions(self):
        for bullet in self.bullets:
            if not bullet.is_active:
                continue
            
            if bullet.is_player_bullet:
                for enemy in self.enemies:
                    if not enemy.is_dead:
                        if bullet.get_rect().colliderect(enemy.get_rect()):
                            bullet.is_active = False
                            enemy.is_dead = True
                            self.explosions.append(Explosion(enemy.x, enemy.y, is_large=True))
                            self.score += 100
                            self.enemies_killed += 1
            else:
                if self.player and not self.player.is_dead:
                    if bullet.get_rect().colliderect(self.player.get_rect()):
                        bullet.is_active = False
                        self.player.is_dead = True
                        self.explosions.append(Explosion(self.player.x, self.player.y, is_large=True))
    
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.terrain_manager:
            self.terrain_manager.draw(self.screen)
        
        for enemy in self.enemies:
            enemy.draw(self.screen)
            enemy.draw_heat_bar(self.screen)
        
        if self.player:
            self.player.draw(self.screen)
            self.player.draw_heat_bar(self.screen)
        
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        for explosion in self.explosions:
            explosion.draw(self.screen)
        
        self.draw_hud()
    
    def draw_hud(self):
        score_text = self.font_medium.render(f"击杀: {self.enemies_killed}/{self.total_enemies}", True, WHITE)
        score_rect = score_text.get_rect()
        self.screen.blit(score_text, (SCREEN_WIDTH - score_rect.width - 30, 30))
        
        instruction1 = self.font_tiny.render("WASD/方向键: 移动  空格: 射击", True, WHITE)
        self.screen.blit(instruction1, (20, SCREEN_HEIGHT - 50))
        
        instruction2 = self.font_tiny.render("提示: 进入水域可快速冷却，但会减速", True, YELLOW)
        self.screen.blit(instruction2, (20, SCREEN_HEIGHT - 80))
    
    def draw_menu(self):
        self.screen.fill(BLACK)
        
        title = self.font_large.render("热量管理坦克大战", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 90))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_medium.render("摒弃血条，热量为王", True, ORANGE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 160))
        self.screen.blit(subtitle, subtitle_rect)
        
        rules = [
            "【核心机制】热量管理系统",
            "  - 移动和射击会增加热量",
            "  - 热量达到100%时自爆",
            "",
            "【动态地形】",
            "  - 冰川(浅蓝色): 被子弹击中会融化成水域",
            "  - 水域(深蓝色): 进入后快速冷却，但移动速度大幅降低",
            "  - 墙壁(灰色): 无法穿越，子弹被阻挡",
            "",
            "【操作】",
            "  - WASD 或 方向键: 移动/旋转",
            "  - 空格键: 射击"
        ]
        
        y_offset = 220
        for rule in rules:
            if rule == "":
                y_offset += 15
                continue
            text = self.font_small.render(rule, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 38
        
        start_text = self.font_medium.render("按 空格键 开始游戏", True, GREEN)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
        self.screen.blit(start_text, start_rect)
    
    def draw_game_over(self):
        self.draw()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("游戏结束", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(game_over_text, game_over_rect)
        
        reason_text = self.font_medium.render("热量过载，坦克自爆！", True, YELLOW)
        reason_rect = reason_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(reason_text, reason_rect)
        
        score_text = self.font_small.render(f"击杀敌人: {self.enemies_killed}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(score_text, score_rect)
        
        restart_text = self.font_medium.render("按 R 键返回菜单", True, GREEN)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 130))
        self.screen.blit(restart_text, restart_rect)
    
    def draw_win(self):
        self.draw()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        win_text = self.font_large.render("胜利！", True, GREEN)
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(win_text, win_rect)
        
        heat_text = self.font_medium.render(f"剩余热量: {int(self.player.heat) if self.player else 0}%", True, YELLOW)
        heat_rect = heat_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(heat_text, heat_rect)
        
        restart_text = self.font_medium.render("按 R 键返回菜单", True, GREEN)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(restart_text, restart_rect)

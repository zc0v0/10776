# 游戏常量和配置
import pygame

# 屏幕设置
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TILE_SIZE = 48

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
DARK_BLUE = (0, 0, 139)
LIGHT_BLUE = (173, 216, 230)
GRAY = (128, 128, 128)

# 地形类型
TERRAIN_GROUND = 0
TERRAIN_ICE = 1
TERRAIN_WATER = 2
TERRAIN_WALL = 3

# 地形颜色
TERRAIN_COLORS = {
    TERRAIN_GROUND: (107, 76, 53),
    TERRAIN_ICE: LIGHT_BLUE,
    TERRAIN_WATER: DARK_BLUE,
    TERRAIN_WALL: GRAY
}

# 玩家设置
PLAYER_SPEED = 3
PLAYER_WATER_SPEED = 1
PLAYER_START_HEAT = 0
PLAYER_MAX_HEAT = 100
PLAYER_EXPLOSION_HEAT = 100
PLAYER_HEAT_FROM_MOVE = 0.12
PLAYER_HEAT_FROM_SHOOT = 12
PLAYER_HEAT_DECAY = 0.08
PLAYER_WATER_COOLING = 6

# 敌人设置
ENEMY_SPEED = 2
ENEMY_MAX_HEAT = 100
ENEMY_SHOOT_INTERVAL = 2000
ENEMY_HEAT_FROM_SHOOT = 15

# 子弹设置
BULLET_SPEED = 8
BULLET_DAMAGE = 25
BULLET_ICE_MELT_RADIUS = 1

# 热量显示
HEAT_BAR_WIDTH = 280
HEAT_BAR_HEIGHT = 28
HEAT_BAR_X = 20
HEAT_BAR_Y = 20

# 游戏状态
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAME_OVER = 2
STATE_WIN = 3

# 初始地形
def create_initial_terrain():
    cols = SCREEN_WIDTH // TILE_SIZE
    rows = SCREEN_HEIGHT // TILE_SIZE
    terrain = []
    
    for _ in range(rows):
        row = [TERRAIN_GROUND] * cols
        terrain.append(row)
    
    # 添加水域
    water_positions = [
        (0, 0), (1, 0), (2, 0), (3, 0),
        (0, 1), (1, 1), (2, 1),
        (cols-4, rows-1), (cols-3, rows-1), (cols-2, rows-1), (cols-1, rows-1),
        (cols-3, rows-2), (cols-2, rows-2), (cols-1, rows-2),
        (cols//2 - 1, rows//2 - 1), (cols//2, rows//2 - 1), (cols//2 + 1, rows//2 - 1),
        (cols//2 - 1, rows//2), (cols//2, rows//2), (cols//2 + 1, rows//2),
    ]
    
    for col, row in water_positions:
        if 0 <= row < rows and 0 <= col < cols:
            terrain[row][col] = TERRAIN_WATER
    
    # 添加冰川
    ice_positions = [
        (0, rows-1), (1, rows-1), (2, rows-1), (3, rows-1),
        (0, rows-2), (1, rows-2), (2, rows-2),
        (cols-4, 0), (cols-3, 0), (cols-2, 0), (cols-1, 0),
        (cols-3, 1), (cols-2, 1), (cols-1, 1),
    ]
    
    for col, row in ice_positions:
        if 0 <= row < rows and 0 <= col < cols:
            terrain[row][col] = TERRAIN_ICE
    
    # 添加墙壁
    wall_positions = [
        (5, 5), (6, 5), (7, 5),
        (cols-6, 5), (cols-7, 5), (cols-8, 5),
        (5, rows-6), (6, rows-6), (7, rows-6),
        (cols-6, rows-6), (cols-7, rows-6), (cols-8, rows-6),
    ]
    
    for col, row in wall_positions:
        if 0 <= row < rows and 0 <= col < cols:
            terrain[row][col] = TERRAIN_WALL
    
    return terrain

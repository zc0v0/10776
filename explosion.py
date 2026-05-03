import pygame
import random


class Explosion:
    def __init__(self, x, y, is_large=True):
        self.x = x
        self.y = y
        self.is_large = is_large
        self.particles = []
        self.lifetime = 0
        self.max_lifetime = 60
        
        if is_large:
            self.create_large_explosion()
        else:
            self.create_small_explosion()
    
    def create_large_explosion(self):
        colors = [(255, 100, 0), (255, 200, 0), (255, 50, 0), (255, 255, 200)]
        for _ in range(30):
            angle = random.uniform(0, 360)
            speed = random.uniform(2, 8)
            size = random.randint(3, 10)
            color = random.choice(colors)
            self.particles.append({
                'x': self.x,
                'y': self.y,
                'vx': speed * pygame.math.Vector2(1, 0).rotate(angle).x,
                'vy': speed * pygame.math.Vector2(1, 0).rotate(angle).y,
                'size': size,
                'color': color,
                'decay': random.uniform(0.9, 0.98)
            })
    
    def create_small_explosion(self):
        colors = [(255, 150, 0), (255, 220, 0)]
        for _ in range(10):
            angle = random.uniform(0, 360)
            speed = random.uniform(1, 4)
            size = random.randint(2, 6)
            color = random.choice(colors)
            self.particles.append({
                'x': self.x,
                'y': self.y,
                'vx': speed * pygame.math.Vector2(1, 0).rotate(angle).x,
                'vy': speed * pygame.math.Vector2(1, 0).rotate(angle).y,
                'size': size,
                'color': color,
                'decay': random.uniform(0.85, 0.95)
            })
    
    def update(self):
        self.lifetime += 1
        
        for particle in self.particles:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['size'] *= particle['decay']
            particle['vx'] *= 0.98
            particle['vy'] *= 0.98
        
        self.particles = [p for p in self.particles if p['size'] > 0.5]
        
        return self.lifetime < self.max_lifetime and len(self.particles) > 0
    
    def draw(self, screen):
        for particle in self.particles:
            if particle['size'] > 0:
                pygame.draw.circle(screen, particle['color'],
                                 (int(particle['x']), int(particle['y'])),
                                 int(particle['size']))

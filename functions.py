import pygame
SHOP_WIDTH = 200
GAME_WIDTH = 800
WIDTH = GAME_WIDTH + SHOP_WIDTH
HEIGHT = 600
FPS = 60
TILE_SIZE = 50

waypoints = [(0, 150), (250, 150), (250, 450), (550, 450), (550, 200), (800, 200)]


#Colors

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (50,50,50)
GREEN = (42, 118, 43)
RED = (231, 80, 60)
BLUE = (50, 150, 220)
YELLOW = (240, 200, 15)

kills = [0]

class Enemy(pygame.sprite.Sprite):
    def __init__(self, waypoints, image_cycle, kills):
        super().__init__()

        self.waypoints = [pygame.math.Vector2(p) for p in waypoints]
        self.pos = pygame.math.Vector2(self.waypoints[0])
        self.kills = kills

        self.image, self.health = next(image_cycle)
        self.rect = self.image.get_rect(center=self.pos)

        self.target_index = 1
        self.speed = 120


    def update(self, dt):
        if self.target_index < len(self.waypoints):
            target = self.waypoints[self.target_index]
            direction = target - self.pos
            distance = direction.length()

            if distance > 0:
                move_step = direction.normalize() * self.speed * dt
                if move_step.length() >= distance:
                    self.pos = pygame.math.Vector2(target)
                    self.target_index += 1
                else:
                    self.pos += move_step
            self.rect.center = self.pos

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()
            self.kills[0] += 1

class Projectile(pygame.sprite.Sprite):
        def __init__(self, start_pos, target, damage):
            super().__init__()
            self.image = pygame.Surface((8, 8))
            self.image.fill(YELLOW)
            self.rect = self.image.get_rect(center=start_pos)

            self.pos = pygame.math.Vector2(start_pos)
            self.target = target
            self.speed = 450
            self.damage = damage

        def update(self, dt):
            if not self.target.alive():
                self.kill()
                return

            direction = self.target.pos - self.pos
            if direction.length() < 10:
                self.target.take_damage(self.damage)
                self.kill()
            else:
                self.pos += direction.normalize() * self.speed * dt
                self.rect.center = self.pos

class Tower(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((40,40))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(center=pos)

        self.pos = pygame.math.Vector2(pos)
        self.range = 160
        self.damage = 35
        self.cooldown = .8
        self.timer = 0

    def update(self, dt, enemies, projectiles):
        self.timer += dt
        if self.timer >= self.cooldown:
            target = self.find_target(enemies)
            if target:
                projectiles.add(Projectile(self.pos, target, self.damage))
                self.timer = 0
    def find_target(self, enemies):
        for enemy in enemies:
            if self.pos.distance_to(enemy.pos) <= self.range:
                return enemy
        return None

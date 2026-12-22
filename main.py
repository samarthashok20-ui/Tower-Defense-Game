import pygame
import sys

WIDTH = 800
HEIGHT = 600
FPS = 60
TILE_SIZE = 50

waypoints = [(0, 150), (250, 150), (250, 450), (550, 450), (550, 200), (800, 200)]

#Colors

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (50,50,50)
GREEN = (40, 180, 100)
RED = (231, 80, 60)
BLUE = (50, 150, 220)
YELLOW = (240, 200, 15)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, waypoints):
        super().__init__()
        self.image = pygame.Surface((26, 26))
        self.image.fill(RED)
        self.rect = self.image.get_rect()

        self.waypoints = [pygame.math.Vector2(p) for p in waypoints]
        self.pos = pygame.math.Vector2(self.waypoints[0])

        self.target_index = 1
        self.speed = 120
        self.health = 100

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
        else:
            self.kill()

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()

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



def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tower Defense")
    clock = pygame.time.Clock()

    enemies = pygame.sprite.Group()
    towers = pygame.sprite.Group()
    projectiles = pygame.sprite.Group()

    occupied_tiles = set()

    spawn_timer = 0
    spawn_interval = 1.5

    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                grid_x = mx // TILE_SIZE
                grid_y = my // TILE_SIZE

                if (grid_x, grid_y) not in occupied_tiles:
                    center_x = grid_x * TILE_SIZE + TILE_SIZE // 2
                    center_y = grid_y * TILE_SIZE + TILE_SIZE // 2
                    towers.add(Tower((center_x, center_y)))
                    occupied_tiles.add((grid_x, grid_y))
        spawn_timer += dt
        if spawn_timer >= spawn_interval:
            enemies.add(Enemy(waypoints))
            spawn_timer = 0

        enemies.update(dt)
        towers.update(dt, enemies, projectiles)
        projectiles.update(dt)

        screen.fill(BLACK)

        for x in range(0, WIDTH, TILE_SIZE):
            pygame.draw.line(screen, GRAY, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, TILE_SIZE):
            pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y) )

        pygame.draw.lines(screen, GREEN, False, waypoints, 6)

        for tower in towers:
            pygame.draw.circle(screen, (40, 60, 80), tower.pos, tower.range, 1)

        towers.draw(screen)
        enemies.draw(screen)
        projectiles.draw(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
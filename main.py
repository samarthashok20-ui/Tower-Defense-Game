import pygame
import sys
import itertools
from functions import *

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption("Tower Defense")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 72)
    small_font = pygame.font.SysFont(None, 32)


    pirate_ship = pygame.transform.scale(pygame.image.load("pirateship.png").convert_alpha(), (60,60))
    pirate = pygame.transform.scale(pygame.image.load("pirate.png").convert_alpha(), (80,80))
    enemy_images = [(pirate, 100), (pirate_ship, 120)]
    full_heart = pygame.transform.scale(pygame.image.load("fullheart.png").convert_alpha(), (32,32))
    half_heart = pygame.transform.scale(pygame.image.load("halfheart.png").convert_alpha(), (32,32))
    coin1 = pygame.transform.scale(pygame.image.load("coin1.png").convert_alpha(), (32,32))
    coin2 = pygame.transform.scale(pygame.image.load("coin2.png").convert_alpha(), (32,32))
    coin3 = pygame.transform.scale(pygame.image.load("coin3.png").convert_alpha(), (32,32))
    coins = [coin1, coin2, coin3]

    image_cycle = itertools.cycle(enemy_images)
    coin_animation = itertools.cycle(coins)
    current_coin = next(coin_animation)
    coin_timer = 0
    coin_int = .45


    enemies = pygame.sprite.Group()
    towers = pygame.sprite.Group()
    projectiles = pygame.sprite.Group()

    occupied_tiles = set()

    spawn_timer = 0
    spawn_interval = 1.5
    player_health = 6
    kills[0] = 0

    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

            if player_health > 0 and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                grid_x = mx // TILE_SIZE
                grid_y = my // TILE_SIZE

                if (grid_x, grid_y) not in occupied_tiles and mx < GAME_WIDTH:
                    center_x = grid_x * TILE_SIZE + TILE_SIZE // 2
                    center_y = grid_y * TILE_SIZE + TILE_SIZE // 2
                    towers.add(Tower((center_x, center_y)))
                    occupied_tiles.add((grid_x, grid_y))

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r: main(); return

        if player_health > 0:
            spawn_timer += dt
            if spawn_timer >= spawn_interval:
                enemies.add(Enemy(waypoints, image_cycle, kills))
                spawn_timer = 0

            enemies.update(dt)

            for enemy in enemies:
                if enemy.pos.x >= GAME_WIDTH:
                    player_health -= 1
                    enemy.kill()


            towers.update(dt, enemies, projectiles)
            projectiles.update(dt)

            screen.fill(GREEN)

            for x in range(0, GAME_WIDTH + 1, TILE_SIZE): #+1 because its not inclusive
                pygame.draw.line(screen, GRAY, (x, 0), (x, HEIGHT))
            for y in range(0, HEIGHT, TILE_SIZE):
                pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y) )

            pygame.draw.lines(screen, BLUE, False, waypoints, 6)

            for tower in towers:
                pygame.draw.circle(screen, (40, 60, 80), tower.pos, tower.range, 1)

            towers.draw(screen)
            enemies.draw(screen)
            projectiles.draw(screen)
            pygame.draw.rect(screen, WHITE, (GAME_WIDTH, 0, SHOP_WIDTH, HEIGHT))
            pygame.draw.rect(screen, BLACK, (GAME_WIDTH, 0, SHOP_WIDTH=0, 0))

            coin_timer += dt
            if coin_timer >= coin_int:
                current_coin = next(coin_animation)
                coin_timer = 0

            for i in range(3):
                heart_value = player_health - (i*2)
                x_pos = 15 + i * 40

                if heart_value >= 2:
                    screen.blit(full_heart, (x_pos, 15))
                if heart_value == 1:
                    screen.blit(half_heart, (x_pos, 15))

            kills_font = small_font.render(str(kills[0]), True, WHITE)
            screen.blit(kills_font, (760, 15))
            screen.blit(current_coin, (725, 10))
                
        else:
            screen.fill(BLACK)
            go_font = font.render("GAME OVER", True, RED)
            restart_font = small_font.render("PRESS \"R\" to Restart", True, WHITE)
            screen.blit(go_font, go_font.get_rect(center=(WIDTH // 2, HEIGHT // 2-30)))
            screen.blit(restart_font, restart_font.get_rect(center=(WIDTH // 2, HEIGHT // 2+30)))
                



        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
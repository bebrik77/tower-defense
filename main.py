import pygame
import math

# --- Настройки ---
WIDTH, HEIGHT = 800, 600
FPS = 60
ENEMY_PATH = [(0, 300), (200, 300), (200, 100), (600, 100), (600, 500), (800, 500)]

pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tower Defense с покупкой башен")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)

# --- Загрузка фона ---
background_img = pygame.image.load("fon.png").convert()
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

# --- Цвета ---
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
GRAY = (50, 50, 50)
BLACK = (0, 0, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)

TOWER_COST = 50
TOWER_PLACEMENT_COOLDOWN = FPS  # 60 тиков = 1 секунда


class Enemy:
    def __init__(self):
        self.path = ENEMY_PATH
        self.x, self.y = self.path[0]
        self.speed = 1.5
        self.path_index = 0
        self.health = 40
        self.radius = 10

    def move(self):
        if self.path_index + 1 >= len(self.path):
            return

        target_x, target_y = self.path[self.path_index + 1]
        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.hypot(dx, dy)

        if dist < self.speed:
            self.path_index += 1
        else:
            self.x += dx / dist * self.speed
            self.y += dy / dist * self.speed

    def draw(self, win):
        pygame.draw.circle(win, RED, (int(self.x), int(self.y)), self.radius)
        pygame.draw.rect(win, RED, (self.x - 20, self.y - 20, 40, 5))
        pygame.draw.rect(win, GREEN, (self.x - 20, self.y - 20, 40 * (self.health / 40), 5))

    def hit(self, damage):
        self.health -= damage

    def is_dead(self):
        return self.health <= 0

    def get_pos(self):
        return (self.x, self.y)


class Tower:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.range = 120
        self.damage = 10
        self.cooldown_max = 60
        self.cooldown = 0

    def draw(self, win):
        pygame.draw.circle(win, GRAY, (self.x, self.y), 15)
        pygame.draw.circle(win, BLUE, (self.x, self.y), self.range, 1)

        if self.cooldown > 0:
            pct = self.cooldown / self.cooldown_max
            pygame.draw.arc(
                win, YELLOW,
                (self.x - 20, self.y - 20, 40, 40),
                math.radians(-90),
                math.radians(-90 + 360 * pct),
                3
            )

    def shoot(self, enemies):
        if self.cooldown > 0:
            self.cooldown -= 1
            return

        for enemy in enemies:
            ex, ey = enemy.get_pos()
            dist = math.hypot(self.x - ex, self.y - ey)
            if dist <= self.range:
                enemy.hit(self.damage)
                self.cooldown = self.cooldown_max
                break


def draw_text(surface, text, x, y, color=BLACK):
    img = font.render(text, True, color)
    surface.blit(img, (x, y))


def main():
    run = True
    enemies = []
    towers = []
    spawn_timer = 0
    money = 100  # стартовые деньги
    placement_cooldown = 0  # счетчик кулдауна для постановки башен

    while run:
        clock.tick(FPS)
        win.blit(background_img, (0, 0))  # рисуем фон

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            # Ставим башню по клику, если хватает денег и кулдаун прошёл
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if placement_cooldown == 0:
                    mx, my = pygame.mouse.get_pos()
                    if 40 < mx < WIDTH - 40 and 40 < my < HEIGHT - 40:
                        if money >= TOWER_COST:
                            towers.append(Tower(mx, my))
                            money -= TOWER_COST
                            placement_cooldown = TOWER_PLACEMENT_COOLDOWN

        # Спавн врагов
        spawn_timer += 1
        if spawn_timer >= 80:
            enemies.append(Enemy())
            spawn_timer = 0

        # Обновление врагов
        for enemy in enemies:
            enemy.move()

        # Атака башен
        for tower in towers:
            tower.shoot(enemies)

        # Проверка убийств врагов и добавление денег
        new_enemies = []
        for enemy in enemies:
            if enemy.is_dead():
                money += 15
            else:
                new_enemies.append(enemy)
        enemies = new_enemies

        # Кулдаун для постановки башен
        if placement_cooldown > 0:
            placement_cooldown -= 1

        # Отрисовка пути
        for i in range(len(ENEMY_PATH) - 1):
            pygame.draw.line(win, BLACK, ENEMY_PATH[i], ENEMY_PATH[i + 1], 5)

        # Отрисовка врагов и башен
        for enemy in enemies:
            enemy.draw(win)

        for tower in towers:
            tower.draw(win)

        # Отрисовка интерфейса
        draw_text(win, f"Деньги: {money}", 10, 10)
        if placement_cooldown > 0:
            cd_sec = round(placement_cooldown / FPS, 2)
            draw_text(win, f"КД на установку: {cd_sec}s", 10, 40, RED)
        else:
            draw_text(win, "КД на установку: 0", 10, 40, GREEN)
        draw_text(win, f"Цена башни: {TOWER_COST}", 10, 70)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()

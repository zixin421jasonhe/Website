"""极简键盘测试 - 用 key.get_pressed()"""
import pygame, sys

pygame.init()
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("按键测试 - 方块动了就是好使")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 40)

x, y = 200, 150
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 唯一用 key.get_pressed()
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w]: y -= 3
    if keys[pygame.K_s]: y += 3
    if keys[pygame.K_a]: x -= 3
    if keys[pygame.K_d]: x += 3

    screen.fill((20, 20, 20))
    pygame.draw.rect(screen, (0, 200, 255), (x-15, y-15, 30, 30))
    pygame.draw.circle(screen, (255, 255, 0), (x, y), 4)

    txt = font.render(f"pos: {int(x)},{int(y)}", True, (200,200,200))
    screen.blit(txt, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()

"""极简测试: 只靠 KEYDOWN/KEYUP 事件驱动移动"""
import pygame, sys

pygame.init()
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("KEYDOWN 测试")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 40)

x, y = 200, 150
speed = 3

# 手动维护按键状态
keys_down = set()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            keys_down.add(event.key)
            print(f"按下: {pygame.key.name(event.key)}")
        if event.type == pygame.KEYUP:
            keys_down.discard(event.key)
            print(f"松开: {pygame.key.name(event.key)}")

    # 根据 keys_down 移动
    if pygame.K_w in keys_down or pygame.K_UP in keys_down:
        y -= speed
    if pygame.K_s in keys_down or pygame.K_DOWN in keys_down:
        y += speed
    if pygame.K_a in keys_down or pygame.K_LEFT in keys_down:
        x -= speed
    if pygame.K_d in keys_down or pygame.K_RIGHT in keys_down:
        x += speed

    screen.fill((20, 20, 20))
    pygame.draw.rect(screen, (0, 200, 255), (x-15, y-15, 30, 30))

    # 显示当前按下的键
    txt = font.render(f"按下: {len(keys_down)} 个键", True, (200,200,200))
    screen.blit(txt, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()

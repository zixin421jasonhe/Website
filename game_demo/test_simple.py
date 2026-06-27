"""超简键盘测试"""
import pygame
import sys

pygame.init()
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("测试")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 48)

x, y = 200, 150
running = True
pressed = {}

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            pressed[event.key] = True
            print(f"按下: {pygame.key.name(event.key)}")
        if event.type == pygame.KEYUP:
            pressed[event.key] = False

    if pressed.get(pygame.K_w): y -= 3
    if pressed.get(pygame.K_s): y += 3
    if pressed.get(pygame.K_a): x -= 3
    if pressed.get(pygame.K_d): x += 3

    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 200, 255), (x-15, y-15, 30, 30))
    
    # 显示按键状态
    txt = font.render(f"W:{pressed.get(pygame.K_w,0)} S:{pressed.get(pygame.K_s,0)}", True, (255,255,255))
    screen.blit(txt, (20, 20))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()

"""键盘输入测试"""
import pygame
import sys

pygame.init()
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("键盘测试 - 按 WASD")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

x, y = 200, 150
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            print(f"KEYDOWN: {pygame.key.name(event.key)}")
    
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w]: y -= 2
    if keys[pygame.K_s]: y += 2
    if keys[pygame.K_a]: x -= 2
    if keys[pygame.K_d]: x += 2
    
    screen.fill((0, 0, 0))
    pygame.draw.rect(screen, (80, 130, 255), (x-15, y-15, 30, 30))
    txt = font.render(f"({x}, {y})", True, (255,255,255))
    screen.blit(txt, (10, 10))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()

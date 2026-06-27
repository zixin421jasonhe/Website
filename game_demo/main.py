"""
像素俯视角砍杀肉鸽 Demo - v2.0（加入升级系统）
功能：WASD 移动 · 自动射击 · 杀怪掉落经验球 · 升级三选一祝福
"""

import pygame
import random
import math
import sys
import ctypes

# ==================== 初始化 ====================
pygame.init()
pygame.key.set_repeat(1, 1)

# 禁用中文输入法
try:
    Imm32 = ctypes.windll.imm32
    hwnd = pygame.display.get_wm_info()['window']
    Imm32.ImmAssociateContextEx(hwnd, None, 0)
except Exception:
    pass

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("像素肉鸽 Demo")
clock = pygame.time.Clock()

# ==================== 颜色 ====================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (80, 130, 255)
YELLOW = (255, 255, 80)
ORANGE = (255, 180, 50)
PURPLE = (200, 80, 255)
CYAN = (50, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (40, 40, 40)

# ==================== 祝福池 ====================
# 攻击系
BLESSING_ATTACK = [
    {"name": "双重射击", "desc": "每次射 2 颗子弹", "id": "double_shot"},
    {"name": "速射",     "desc": "攻速翻倍",        "id": "fast_shot"},
    {"name": "穿透弹",   "desc": "子弹穿透 1 个敌人", "id": "pierce"},
]
# 效率系
BLESSING_EFFICIENCY = [
    {"name": "经验磁铁", "desc": "经验自动飞向玩家", "id": "exp_magnet"},
    {"name": "双倍经验", "desc": "经验球数量翻倍",   "id": "double_exp"},
    {"name": "快速成长", "desc": "升级所需经验 -30%", "id": "fast_level"},
]
# 存活系
BLESSING_SURVIVAL = [
    {"name": "生命恢复", "desc": "每 5 秒回 1 血",   "id": "regen"},
    {"name": "护盾",     "desc": "抵挡 1 次伤害",    "id": "shield"},
    {"name": "移速提升", "desc": "移动速度 +30%",    "id": "speed_boost"},
]

ALL_BLESSING_POOLS = [BLESSING_ATTACK, BLESSING_EFFICIENCY, BLESSING_SURVIVAL]

def pick_blessings():
    """从三系各随机抽一个，返回 3 个祝福（已打乱顺序）"""
    chosen = []
    for pool in ALL_BLESSING_POOLS:
        chosen.append(random.choice(pool))
    random.shuffle(chosen)
    return chosen

# ==================== 玩家类 ====================
class Player:
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.size = 20
        self.base_speed = 4
        self.speed = self.base_speed
        self.hp = 5
        self.max_hp = 5
        self.shoot_cooldown = 0
        self.shoot_delay = 60  # 1 发/秒

        # 祝福状态
        self.double_shot = False
        self.pierce = False
        self.regen_timer = 0
        self.has_shield = False
        self.exp_magnet = False
        self.double_exp = False
        self.level_cost_mod = 0  # 0=正常，负=减少

        # 经验/等级
        self.exp = 0
        self.level = 1
        self.exp_to_next = 20  # 升到 2 级所需经验

    def reset(self):
        """重置到初始状态（重新开始用）"""
        self.__init__()

    # ---------- 移动 ----------
    def update_move(self, dx, dy):
        self.x += dx * self.speed
        self.y += dy * self.speed
        self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
        self.y = max(self.size, min(SCREEN_HEIGHT - self.size, self.y))

    # ---------- 攻击 ----------
    def auto_shoot(self, enemies):
        """朝最近的敌人自动射击，返回新子弹列表"""
        self.shoot_cooldown = max(0, self.shoot_cooldown - 1)
        if self.shoot_cooldown > 0:
            return []

        closest_enemy = None
        closest_dist = float('inf')
        for enemy in enemies:
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            dist = math.hypot(dx, dy)
            if dist < closest_dist:
                closest_dist = dist
                closest_enemy = enemy

        if closest_enemy is None:
            return []

        self.shoot_cooldown = self.shoot_delay
        bullets = []
        bullets.append(Bullet(self.x, self.y, closest_enemy.x, closest_enemy.y, pierce=self.pierce))
        if self.double_shot:
            # 第二颗子弹偏移 15 度
            angle = random.uniform(-0.25, 0.25)
            bullets.append(Bullet(self.x, self.y, closest_enemy.x, closest_enemy.y,
                                  offset_angle=angle, pierce=self.pierce))
        return bullets

    # ---------- 经验 ----------
    def add_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_next:
            self.exp -= self.exp_to_next
            self.level += 1
            # 下一级所需经验递增
            self.exp_to_next = int(self.exp_to_next * 1.3 * (1 - self.level_cost_mod * 0.3))
            if self.exp_to_next < 10:
                self.exp_to_next = 10
            return True  # 升级了
        return False

    # ---------- 祝福应用 ----------
    def apply_blessing(self, blessing_id):
        if blessing_id == "double_shot":
            self.double_shot = True
        elif blessing_id == "fast_shot":
            self.shoot_delay = max(10, self.shoot_delay // 2)
        elif blessing_id == "pierce":
            self.pierce = True
        elif blessing_id == "exp_magnet":
            self.exp_magnet = True
        elif blessing_id == "double_exp":
            self.double_exp = True
        elif blessing_id == "fast_level":
            self.level_cost_mod = 0.3
            # 立即重算当前所需经验
            self.exp_to_next = int(self.exp_to_next * 0.7)
            if self.exp_to_next < 10:
                self.exp_to_next = 10
        elif blessing_id == "regen":
            self.regen_timer = 0
        elif blessing_id == "shield":
            self.has_shield = True
        elif blessing_id == "speed_boost":
            self.speed = self.base_speed * 1.3

    # ---------- 受伤 ----------
    def take_damage(self, amount):
        if self.has_shield:
            self.has_shield = False
            return False  # 护盾挡住了
        self.hp -= amount
        return self.hp <= 0

    # ---------- 绘制 ----------
    def draw(self, surface):
        # 玩家方块
        pygame.draw.rect(surface, BLUE,
                         (self.x - self.size, self.y - self.size,
                          self.size * 2, self.size * 2))
        # 护盾指示
        if self.has_shield:
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)),
                               self.size + 6, 3)
        # 血条
        bar_width = 40
        bar_height = 5
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(surface, RED,
                         (self.x - bar_width // 2, self.y - self.size - 10,
                          bar_width, bar_height))
        pygame.draw.rect(surface, GREEN,
                         (self.x - bar_width // 2, self.y - self.size - 10,
                          bar_width * hp_ratio, bar_height))


# ==================== 子弹类 ====================
class Bullet:
    def __init__(self, x, y, target_x, target_y, offset_angle=0, pierce=False):
        self.x = x
        self.y = y
        self.size = 6
        self.speed = 8
        self.pierce = pierce
        self.hit_enemies = []  # 已穿透的敌人（每个只穿透一次）

        dx = target_x - x
        dy = target_y - y
        dist = math.hypot(dx, dy)
        if dist == 0:
            dx, dy = 0, -1
        else:
            dx /= dist
            dy /= dist

        # 如果偏移角度不为 0，旋转方向向量
        if offset_angle != 0:
            cos_a = math.cos(offset_angle)
            sin_a = math.sin(offset_angle)
            new_dx = dx * cos_a - dy * sin_a
            new_dy = dx * sin_a + dy * cos_a
            dx, dy = new_dx, new_dy

        self.vx = dx * self.speed
        self.vy = dy * self.speed

    def update(self):
        self.x += self.vx
        self.y += self.vy
        return (self.x < -50 or self.x > SCREEN_WIDTH + 50 or
                self.y < -50 or self.y > SCREEN_HEIGHT + 50)

    def draw(self, surface):
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.size)

    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                           self.size * 2, self.size * 2)

    def has_hit(self, enemy):
        return enemy in self.hit_enemies

    def add_hit(self, enemy):
        self.hit_enemies.append(enemy)


# ==================== 敌人类 ====================
class Enemy:
    def __init__(self):
        side = random.choice(['top', 'bottom', 'left', 'right'])
        if side == 'top':
            self.x = random.randint(0, SCREEN_WIDTH)
            self.y = -30
        elif side == 'bottom':
            self.x = random.randint(0, SCREEN_WIDTH)
            self.y = SCREEN_HEIGHT + 30
        elif side == 'left':
            self.x = -30
            self.y = random.randint(0, SCREEN_HEIGHT)
        else:
            self.x = SCREEN_WIDTH + 30
            self.y = random.randint(0, SCREEN_HEIGHT)

        self.size = 16
        self.speed = random.uniform(1.5, 2.5)
        self.hp = 2
        self.max_hp = 2

    def update(self, player_x, player_y):
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, RED,
                         (self.x - self.size, self.y - self.size,
                          self.size * 2, self.size * 2))
        bar_width = 24
        bar_height = 4
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(surface, RED,
                         (self.x - bar_width // 2, self.y - self.size - 6,
                          bar_width, bar_height))
        pygame.draw.rect(surface, GREEN,
                         (self.x - bar_width // 2, self.y - self.size - 6,
                          bar_width * hp_ratio, bar_height))

    def take_damage(self, amount):
        self.hp -= amount
        return self.hp <= 0

    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                           self.size * 2, self.size * 2)

    def collides_with(self, other_rect):
        return self.get_rect().colliderect(other_rect)


# ==================== 经验球 ====================
class ExpOrb:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 5
        self.value = 5  # 经验值
        self.speed = 3  # 被磁铁吸引时的速度
        self.lifetime = 600  # 10 秒后消失 (60fps * 10)

    def update(self):
        self.lifetime -= 1
        return self.lifetime <= 0

    def draw(self, surface):
        # 闪烁效果
        glow = int(5 + 3 * math.sin(pygame.time.get_ticks() * 0.005))
        pygame.draw.circle(surface, GREEN, (int(self.x), int(self.y)), self.size + glow // 2)
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.size)

    def get_rect(self):
        return pygame.Rect(self.x - 10, self.y - 10, 20, 20)

    def attracted_to(self, player):
        """被经验磁铁吸引，朝玩家移动"""
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed


# ==================== 粒子特效 ====================
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.life = random.randint(10, 20)
        self.max_life = self.life
        self.color = color
        self.size = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        return self.life <= 0

    def draw(self, surface):
        alpha = self.life / self.max_life
        size = int(self.size * alpha) + 1
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), size)


# ==================== UI 辅助 ====================
def draw_text(surface, text, size, x, y, color=WHITE, center=False):
    font = pygame.font.Font(None, size)
    img = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(img, rect)


# ==================== 祝福选择面板 ====================
class BlessingPanel:
    def __init__(self, blessings):
        self.blessings = blessings  # 3 个祝福
        self.selected_index = -1
        self.box_width = 200
        self.box_height = 120
        self.spacing = 30
        total_w = self.box_width * 3 + self.spacing * 2
        self.start_x = (SCREEN_WIDTH - total_w) // 2
        self.start_y = SCREEN_HEIGHT // 2 - 60

    def handle_click(self, mx, my):
        for i in range(3):
            bx = self.start_x + i * (self.box_width + self.spacing)
            by = self.start_y
            if bx <= mx <= bx + self.box_width and by <= my <= by + self.box_height:
                return i
        return -1

    def draw(self, surface):
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        surface.blit(overlay, (0, 0))

        # 标题
        draw_text(surface, "✦ 升级！选择祝福 ✦", 42,
                  SCREEN_WIDTH // 2, self.start_y - 70, YELLOW, center=True)
        draw_text(surface, f"点击选择", 24,
                  SCREEN_WIDTH // 2, self.start_y - 35, GRAY, center=True)

        # 三个祝福卡片
        colors = [(255, 100, 100), (100, 255, 100), (100, 100, 255)]
        labels = ["⚔️ 攻击", "⬆️ 效率", "❤️ 存活"]

        for i, blessing in enumerate(self.blessings):
            bx = self.start_x + i * (self.box_width + self.spacing)
            by = self.start_y

            # 卡片背景
            card_color = colors[i]
            pygame.draw.rect(surface, DARK_GRAY, (bx, by, self.box_width, self.box_height))
            pygame.draw.rect(surface, card_color, (bx, by, self.box_width, self.box_height), 3)

            # 系别标签
            draw_text(surface, labels[i], 18, bx + self.box_width // 2, by + 10, card_color, center=True)

            # 祝福名称
            draw_text(surface, blessing["name"], 28, bx + self.box_width // 2, by + 40, WHITE, center=True)

            # 祝福描述
            draw_text(surface, blessing["desc"], 18, bx + self.box_width // 2, by + 75, GRAY, center=True)

        # 右下角提示
        draw_text(surface, "祝福可叠加，放心选择", 16,
                  SCREEN_WIDTH - 10, SCREEN_HEIGHT - 10, GRAY, center=True)


# ==================== 游戏主循环 ====================
def main():
    player = Player()
    bullets = []
    enemies = []
    particles = []
    orbs = []

    spawn_timer = 0
    spawn_interval = 120  # 初始 2 秒一波
    score = 0
    running = True
    game_over = False
    level_up = False
    blessing_panel = None
    show_level_up_effect = 0  # 升级闪光的计时

    while running:
        # ======== 事件处理 ========
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if game_over and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    player = Player()
                    bullets.clear()
                    enemies.clear()
                    particles.clear()
                    orbs.clear()
                    score = 0
                    spawn_timer = 0
                    spawn_interval = 120
                    game_over = False

            # 升级面板点击
            if level_up and blessing_panel and event.type == pygame.MOUSEBUTTONDOWN:
                idx = blessing_panel.handle_click(*event.pos)
                if idx >= 0:
                    chosen = blessing_panel.blessings[idx]
                    player.apply_blessing(chosen["id"])
                    # 粒子庆祝
                    for _ in range(30):
                        particles.append(Particle(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, YELLOW))
                    level_up = False
                    blessing_panel = None
                    show_level_up_effect = 30

        # ======== 游戏进行中 ========
        if not game_over and not level_up:
            keys = pygame.key.get_pressed()
            dx, dy = 0, 0
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                dy -= 1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dy += 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                dx -= 1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                dx += 1
            if dx != 0 and dy != 0:
                dx *= 0.707
                dy *= 0.707
            player.update_move(dx, dy)

            # ---- 自动射击 ----
            bullets.extend(player.auto_shoot(enemies))

            # ---- 生命恢复 ----
            if player.regen_timer > 0:
                player.regen_timer -= 1
            else:
                if player.regen_timer == 0 and player.hp < player.max_hp:
                    player.hp += 1
                    player.regen_timer = 300  # 5 秒 (60fps * 5)
                    particles.append(Particle(player.x, player.y, GREEN))

            # ---- 生成敌人 - 跟等级挂钩 ----
            spawn_timer += 1
            if spawn_timer >= spawn_interval:
                spawn_timer = 0
                enemies.append(Enemy())
                # 等级越高越快：初始 120 帧(2秒)，每升一级减 6 帧，最快 30 帧(0.5秒)
                spawn_interval = max(30, 120 - player.level * 6)

            # ---- 更新子弹 ----
            for bullet in bullets[:]:
                if bullet.update():
                    bullets.remove(bullet)

            # ---- 更新敌人 ----
            for enemy in enemies:
                enemy.update(player.x, player.y)

            # ---- 子弹碰撞检测 ----
            for bullet in bullets[:]:
                bullet_rect = bullet.get_rect()
                for enemy in enemies[:]:
                    if enemy.collides_with(bullet_rect) and not bullet.has_hit(enemy):
                        bullet.add_hit(enemy)
                        if not bullet.pierce:
                            if bullet in bullets:
                                bullets.remove(bullet)
                        if enemy.take_damage(1):
                            enemies.remove(enemy)
                            score += 10

                            # ---- 掉落经验球 ----
                            exp_count = 2 if player.double_exp else 1
                            for _ in range(exp_count):
                                orbs.append(ExpOrb(enemy.x + random.randint(-10, 10),
                                                   enemy.y + random.randint(-10, 10)))

                            # 死亡粒子
                            for _ in range(10):
                                particles.append(Particle(enemy.x, enemy.y, RED))
                        break

            # ---- 经验球 ----
            for orb in orbs[:]:
                # 磁铁吸引
                if player.exp_magnet:
                    orb.attracted_to(player)

                if orb.update():
                    orbs.remove(orb)
                    continue

                # 拾取（小范围）
                if math.hypot(player.x - orb.x, player.y - orb.y) < 25:
                    leveled = player.add_exp(orb.value)
                    orbs.remove(orb)
                    # 拾取反馈粒子
                    for _ in range(5):
                        particles.append(Particle(orb.x, orb.y, YELLOW))
                    if leveled:
                        level_up = True
                        blessing_panel = BlessingPanel(pick_blessings())
                        # 升级闪光
                        show_level_up_effect = 20

            # ---- 敌人碰撞玩家 ----
            player_rect = pygame.Rect(player.x - player.size, player.y - player.size,
                                      player.size * 2, player.size * 2)
            for enemy in enemies[:]:
                if enemy.collides_with(player_rect):
                    if player.take_damage(1):
                        game_over = True
                        for _ in range(20):
                            particles.append(Particle(player.x, player.y, BLUE))
                    enemies.remove(enemy)

            # ---- 更新粒子 ----
            for particle in particles[:]:
                if particle.update():
                    particles.remove(particle)

        # ======== 绘制 ========
        screen.fill(BLACK)

        for particle in particles:
            particle.draw(screen)

        for orb in orbs:
            orb.draw(screen)

        for enemy in enemies:
            enemy.draw(screen)

        for bullet in bullets:
            bullet.draw(screen)

        if not game_over:
            player.draw(screen)

        # ---- HUD ----
        draw_text(screen, f"得分: {score}", 24, 10, 10)
        draw_text(screen, f"生命: {'♥' * player.hp}", 24, 10, 35)
        draw_text(screen, f"敌人: {len(enemies)}", 24, 10, 60)

        # ---- 经验条 ----
        bar_x, bar_y = 10, 90
        bar_w, bar_h = 200, 12
        exp_ratio = player.exp / player.exp_to_next
        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_w, bar_h))
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, int(bar_w * exp_ratio), bar_h))
        draw_text(screen, f"Lv.{player.level}", 18, bar_x + bar_w + 10, bar_y - 2)
        draw_text(screen, f"EXP", 16, bar_x + bar_w // 2, bar_y - 2, WHITE, center=True)

        # ---- 祝福列表（小图标显示已有祝福） ----
        blessing_names = []
        if player.double_shot: blessing_names.append("双重射击")
        if player.shoot_delay < 60: blessing_names.append("速射")
        if player.pierce: blessing_names.append("穿透弹")
        if player.exp_magnet: blessing_names.append("经验磁铁")
        if player.double_exp: blessing_names.append("双倍经验")
        if player.level_cost_mod > 0: blessing_names.append("快速成长")
        if player.regen_timer >= 0 and player.hp < player.max_hp: blessing_names.append("生命恢复")
        if player.has_shield: blessing_names.append("护盾")
        if player.speed > player.base_speed: blessing_names.append("移速提升")
        # 更准确的 regen 检测
        if hasattr(player, 'regen_timer') and player.regen_timer >= 0:
            if "生命恢复" not in blessing_names and player.regen_timer <= 300:
                # 用有没有设置过来判断
                pass

        # 简单记录已有祝福（用另一个方式）
        active_blessings = []
        if player.double_shot: active_blessings.append("⚔️双重射击")
        if player.shoot_delay < 60: active_blessings.append("⚔️速射")
        if player.pierce: active_blessings.append("⚔️穿透弹")
        if player.exp_magnet: active_blessings.append("⬆️经验磁铁")
        if player.double_exp: active_blessings.append("⬆️双倍经验")
        if player.level_cost_mod > 0: active_blessings.append("⬆️快速成长")
        if player.regen_timer <= 300: active_blessings.append("❤️生命恢复")
        if player.has_shield: active_blessings.append("❤️护盾")
        if player.speed > player.base_speed: active_blessings.append("❤️移速提升")

        if active_blessings:
            txt = " | ".join(active_blessings[:5])  # 最多显示 5 个
            draw_text(screen, txt, 16, 10, 115, CYAN)

        # ---- 升级闪光效果 ----
        if show_level_up_effect > 0:
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash.set_alpha(min(100, show_level_up_effect * 5))
            flash.fill(YELLOW)
            screen.blit(flash, (0, 0))
            show_level_up_effect -= 1

        # ---- 升级面板 ----
        if level_up and blessing_panel:
            blessing_panel.draw(screen)

        # ---- Game Over ----
        if game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            draw_text(screen, "GAME OVER", 64,
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40, RED, center=True)
            draw_text(screen, f"最终得分: {score}  |  等级: Lv.{player.level}", 32,
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20, WHITE, center=True)
            draw_text(screen, "按 R 重新开始", 28,
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60, YELLOW, center=True)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()

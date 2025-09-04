import pygame
import random
import sys
import json
import os

# --- เริ่มต้น pygame ---
pygame.init()
pygame.mixer.init()

# --- ขนาดหน้าต่าง ---
WIDTH, HEIGHT = 1024, 800
CELL_SIZE = 50
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game Deluxe Ultimate (By tana pittayatanadol)")

# --- สี ---
WHITE = (255, 255, 255)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 100, 0)
DARK_BLUE = (10, 10, 40)
YELLOW = (255, 255, 150)
BLUE = (50, 255, 255)
PURPLE = (150, 0, 255)

# --- โหลดฟอนต์ภาษาไทย (.ttf) ---
FONT_PATH = "THSarabunNew.ttf"
font = pygame.font.Font(FONT_PATH, 28)

# --- โหลดภาพอาหาร ---
food_img = pygame.image.load('food.png')
food_img = pygame.transform.scale(food_img, (CELL_SIZE, CELL_SIZE))

# --- โหลดเสียง ---
eat_sound = pygame.mixer.Sound('eat.wav')
hover_sound = pygame.mixer.Sound('hover.wav')
click_sound = pygame.mixer.Sound('click.wav')

# --- เพลงพื้นหลัง ---
pygame.mixer.music.load('bgm.mp3')
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)

# --- Clock ---
clock = pygame.time.Clock()

# --- ดาวสำหรับพื้นหลัง ---
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3)] for _ in range(80)]

# --- ไฟล์คะแนน ---
HIGHSCORE_FILE = "highscore.json"

# โหลด Top Score
def load_highscores():
    if os.path.exists(HIGHSCORE_FILE):
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

# บันทึก Top Score
def save_highscores(highscores):
    with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
        json.dump(highscores, f, ensure_ascii=False, indent=4)

# --- วาดพื้นหลังอวกาศ ---
def draw_space_bg():
    win.fill(DARK_BLUE)
    for star in stars:
        color = random.choice([WHITE, YELLOW, BLUE, PURPLE])
        pygame.draw.circle(win, color, (star[0], star[1]), star[2])
        star[1] += 1
        if star[1] > HEIGHT:
            star[0] = random.randint(0, WIDTH)
            star[1] = random.randint(-20, 0)
            star[2] = random.randint(1, 3)

# --- วาด Snake ---
def draw_snake(snake_body, direction):
    trail_colors = [(0, 255, 255), (0, 200, 255), (150, 0, 255)]
    for i, pos in enumerate(snake_body):
        color = trail_colors[i % len(trail_colors)]
        glow = pygame.Surface((CELL_SIZE+12, CELL_SIZE+12), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (*color, 80), (0,0,CELL_SIZE+12,CELL_SIZE+12))
        win.blit(glow, (pos[0]-6, pos[1]-6))
        pygame.draw.ellipse(win, color, (pos[0], pos[1], CELL_SIZE, CELL_SIZE-5))
        pygame.draw.ellipse(win, DARK_GREEN, (pos[0], pos[1], CELL_SIZE, CELL_SIZE-5), 2)

    # Head + Eyes
    head_x, head_y = snake_body[0]
    pygame.draw.ellipse(win, trail_colors[0], (head_x, head_y, CELL_SIZE, CELL_SIZE-5))
    pygame.draw.ellipse(win, DARK_GREEN, (head_x, head_y, CELL_SIZE, CELL_SIZE-5), 2)

    eye_size = CELL_SIZE // 5
    offset = CELL_SIZE // 4
    if direction == 'UP':
        eye_pos = [(head_x + offset, head_y + eye_size),
                   (head_x + CELL_SIZE - 2*eye_size, head_y + eye_size)]
    elif direction == 'DOWN':
        eye_pos = [(head_x + offset, head_y + CELL_SIZE - 2*eye_size),
                   (head_x + CELL_SIZE - 2*eye_size, head_y + CELL_SIZE - 2*eye_size)]
    elif direction == 'LEFT':
        eye_pos = [(head_x + eye_size, head_y + offset),
                   (head_x + eye_size, head_y + CELL_SIZE - 2*eye_size)]
    else: # RIGHT
        eye_pos = [(head_x + CELL_SIZE - 2*eye_size, head_y + offset),
                   (head_x + CELL_SIZE - 2*eye_size, head_y + CELL_SIZE - 2*eye_size)]

    for ex, ey in eye_pos:
        pygame.draw.ellipse(win, WHITE, (ex, ey, eye_size, eye_size))
        pygame.draw.ellipse(win, DARK_GREEN, (ex, ey, eye_size, eye_size), 1)

# --- วาดคะแนน ---
def show_score(score):
    score_surface = font.render(f'คะแนน: {score}', True, WHITE)
    win.blit(score_surface, (10, 10))

# --- วาด Level ---
def show_level(level):
    level_surface = font.render(f'เลเวล: {level}', True, (255, 255, 0))
    win.blit(level_surface, (WIDTH - 120, 10))

# --- วาดกำแพง ---
def draw_obstacles(obstacles):
    for obs in obstacles:
        pygame.draw.rect(win, (255, 0, 0), (obs[0], obs[1], CELL_SIZE, CELL_SIZE))

# --- แจ้งเตือน Level Up ---
def show_level_up(level):
    msg = font.render(f"เลเวลอัป! ตอนนี้คุณอยู่เลเวล {level}", True, (255, 255, 0))
    win.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - msg.get_height()//2))
    pygame.display.update()
    pygame.time.delay(1200)

# --- Game Over ---
def game_over(score, player_name):
    highscores = load_highscores()
    highscores.append({"name": player_name, "score": score})
    highscores = sorted(highscores, key=lambda x: x["score"], reverse=True)[:10]
    save_highscores(highscores)

    draw_space_bg()
    msg = font.render(f"เกมจบ! {player_name} ได้คะแนน {score}", True, RED)
    win.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - msg.get_height()//2))
    pygame.display.update()
    pygame.time.delay(2500)
    main_menu()

# --- ปุ่มเมนู ---
class Button:
    def __init__(self, text, pos, base_color, hover_color, action=None):
        self.text = text
        self.pos = pos
        self.base_color = base_color
        self.hover_color = hover_color
        self.action = action
        self.rect = pygame.Rect(pos[0]-100, pos[1]-25, 200, 50)
        self.hovered = False

    def draw(self, surface, mouse_pos):
        color = self.base_color
        if self.rect.collidepoint(mouse_pos):
            color = self.hover_color
            if not self.hovered:
                hover_sound.play()
                self.hovered = True
            glow = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            pygame.draw.rect(glow, (*color, 50), glow.get_rect(), border_radius=12)
            surface.blit(glow, self.rect.topleft)
        else:
            self.hovered = False
        text_surface = font.render(self.text, True, color)
        surface.blit(text_surface, (self.pos[0]-text_surface.get_width()//2,
                                    self.pos[1]-text_surface.get_height()//2))

    def click(self, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            click_sound.play()
            return True
        return False

buttons = [
    Button("เริ่มเกม", (WIDTH//2, 600), GREEN, BLUE, action="start"),
    Button("ออก", (WIDTH//2, 650), RED, PURPLE, action="quit")
]

# --- กรอกชื่อผู้เล่น ---
def get_player_name():
    name = ""
    while True:
        draw_space_bg()
        prompt_surface = font.render("กรอกชื่อผู้เล่น (Enter เพื่อยืนยัน): " + name, True, WHITE)
        win.blit(prompt_surface, (WIDTH//2 - prompt_surface.get_width()//2, HEIGHT//2))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return name if name.strip() != "" else "ผู้เล่น"
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                else:
                    name += event.unicode

# --- เมนูหลัก ---
def main_menu():
    while True:
        draw_space_bg()
        title_surface = font.render("เกมงู Deluxe Ultimate", True, WHITE)
        win.blit(title_surface, (WIDTH//2 - title_surface.get_width()//2, 50))

        highscores = load_highscores()
        y_offset = 120
        for i, hs in enumerate(highscores):
            hs_surface = font.render(f"{i+1}. {hs['name']} - {hs['score']}", True, WHITE)
            win.blit(hs_surface, (WIDTH//2 - hs_surface.get_width()//2, y_offset))
            y_offset += 30

        mouse_pos = pygame.mouse.get_pos()
        for button in buttons:
            button.draw(win, mouse_pos)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for button in buttons:
                    if button.click(mouse_pos):
                        if button.action == "start":
                            player_name = get_player_name()
                            main_game(player_name)
                        elif button.action == "quit":
                            pygame.quit(); sys.exit()

# --- เกมหลัก ---
def main_game(player_name):
    snake_pos = [CELL_SIZE*2, CELL_SIZE*2]
    snake_body = [[CELL_SIZE*2, CELL_SIZE*2]]
    food_pos = [random.randrange(0, WIDTH//CELL_SIZE)*CELL_SIZE,
                random.randrange(0, HEIGHT//CELL_SIZE)*CELL_SIZE]
    food_spawn = True

    direction = 'RIGHT'
    change_to = direction
    speed = 7
    score = 0
    level = 1
    foods_eaten = 0
    obstacles = []

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                # รองรับทั้งปุ่มลูกศร และ W, A, S, D
                if (event.key == pygame.K_UP or event.key == pygame.K_w) and direction != 'DOWN':
                    change_to = 'UP'
                elif (event.key == pygame.K_DOWN or event.key == pygame.K_s) and direction != 'UP':
                    change_to = 'DOWN'
                elif (event.key == pygame.K_LEFT or event.key == pygame.K_a) and direction != 'RIGHT':
                    change_to = 'LEFT'
                elif (event.key == pygame.K_RIGHT or event.key == pygame.K_d) and direction != 'LEFT':
                    change_to = 'RIGHT'

        direction = change_to

        # Snake Move
        if direction == 'UP': snake_pos[1] -= CELL_SIZE
        if direction == 'DOWN': snake_pos[1] += CELL_SIZE
        if direction == 'LEFT': snake_pos[0] -= CELL_SIZE
        if direction == 'RIGHT': snake_pos[0] += CELL_SIZE

        # Snake กินอาหาร
        snake_body.insert(0, list(snake_pos))
        if snake_pos == food_pos:
            score += 1
            foods_eaten += 1
            eat_sound.play()
            food_spawn = False
            speed += 0.3

            if foods_eaten % 5 == 0:
                level += 1
                speed += 1
                show_level_up(level)

                # สร้างกำแพงเพิ่มตั้งแต่เลเวล 3
                if level >= 3:
                    for _ in range(level - 2):
                        ox = random.randrange(0, WIDTH//CELL_SIZE) * CELL_SIZE
                        oy = random.randrange(0, HEIGHT//CELL_SIZE) * CELL_SIZE
                        obstacles.append([ox, oy])
        else:
            snake_body.pop()

        if not food_spawn:
            food_pos = [random.randrange(0, WIDTH//CELL_SIZE)*CELL_SIZE,
                        random.randrange(0, HEIGHT//CELL_SIZE)*CELL_SIZE]
            food_spawn = True

        # --- วาดเกม ---
        draw_space_bg()
        draw_snake(snake_body, direction)
        draw_obstacles(obstacles)
        win.blit(food_img, (food_pos[0], food_pos[1]))
        show_score(score)
        show_level(level)

        # --- ตรวจสอบ Game Over ---
        if (snake_pos[0] < 0 or snake_pos[0] > WIDTH - CELL_SIZE or
            snake_pos[1] < 0 or snake_pos[1] > HEIGHT - CELL_SIZE):
            game_over(score, player_name)

        # ชนตัวเอง
        for block in snake_body[1:]:
            if snake_pos == block:
                game_over(score, player_name)

        # ชนกำแพง
        for obs in obstacles:
            if snake_pos == obs:
                game_over(score, player_name)

        pygame.display.update()
        clock.tick(speed)

# --- เริ่มเกมจากเมนู ---
main_menu()

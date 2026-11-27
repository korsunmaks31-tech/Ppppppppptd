# -*- coding: utf-8 -*-
#  ПОЛИЦЕЙСКАЯ ПОГОНЯ
#  Управление: стрелки или WASD. Пробел — рестарт после проигрыша.
import turtle
import random

# ================== НАСТРОЙКИ (можно менять!) ==================
WINDOW_W         = 800      # ширина окна
WINDOW_H         = 600      # высота окна
GAME_SPEED_MS    = 20       # пауза между кадрами: меньше = быстрее игра
CAR_SPEED        = 4.0      # скорость полицейской машины
TURN_SPEED       = 6        # скорость поворота (градусов за кадр)
CRIMINAL_SPEED   = 2.2      # скорость машин преступников
CRIMINAL_COUNT   = 3        # сколько преступников на карте
PEDESTRIAN_COUNT = 5        # сколько пешеходов ходит по улицам
PEDESTRIAN_SPEED = 1.2      # скорость пешеходов
CATCH_DISTANCE   = 32       # на таком расстоянии преступник пойман
HIT_DISTANCE     = 20       # на таком расстоянии сбит пешеход
FLEE_DISTANCE    = 160      # с такого расстояния преступник убегает
POLICE_COLOR     = "royal blue"
CRIMINAL_COLORS  = ["firebrick", "dark orange", "purple"]
PEDESTRIAN_COLORS = ["dark green", "brown", "olive"]
START_LIVES      = 3        # сколько жизней в начале
BORDER           = 25       # отступ стен от края окна
# ================================================================

score = 0
lives = START_LIVES
high_score = 0
game_over = False
frame = 0
hit_cooldown = 0
flash_timer = 0

screen = turtle.Screen()
screen.setup(WINDOW_W, WINDOW_H)
screen.bgcolor("lightgray")
screen.title("ПОЛИЦЕЙСКАЯ ПОГОНЯ")
screen.tracer(0)

half_w = WINDOW_W / 2 - BORDER
half_h = WINDOW_H / 2 - BORDER

# --- стены ---
walls = turtle.Turtle()
walls.hideturtle()
walls.penup()
walls.pensize(12)
walls.color("dim gray")
walls.goto(-half_w, half_h)
walls.pendown()
walls.goto(half_w, half_h)
walls.goto(half_w, -half_h)
walls.goto(-half_w, -half_h)
walls.goto(-half_w, half_h)

# --- игрок: полицейская машина ---
player = turtle.Turtle()
player.shape("square")
player.shapesize(1.2, 2.2)
player.penup()
player.color(POLICE_COLOR)
player.setheading(90)

# --- мигалка ---
siren = turtle.Turtle()
siren.shape("circle")
siren.shapesize(0.4, 0.4)
siren.penup()

# --- преступники ---
criminals = []
for i in range(CRIMINAL_COUNT):
    c = turtle.Turtle()
    c.shape("square")
    c.shapesize(1.0, 1.8)
    c.penup()
    c.color(random.choice(CRIMINAL_COLORS))
    c.goto(random.randint(-int(half_w) + 50, int(half_w) - 50),
           random.randint(-int(half_h) + 50, int(half_h) - 50))
    c.setheading(random.randint(0, 359))
    criminals.append(c)

# --- пешеходы ---
pedestrians = []
for i in range(PEDESTRIAN_COUNT):
    p = turtle.Turtle()
    p.shape("circle")
    p.shapesize(0.5, 0.5)
    p.penup()
    p.color(random.choice(PEDESTRIAN_COLORS))
    p.goto(random.randint(-int(half_w) + 50, int(half_w) - 50),
           random.randint(-int(half_h) + 50, int(half_h) - 50))
    p.setheading(random.randint(0, 359))
    pedestrians.append(p)

# --- табло и сообщения ---
hud = turtle.Turtle()
hud.hideturtle()
hud.penup()

message = turtle.Turtle()
message.hideturtle()
message.penup()
message.goto(0, 40)
message.color("dark green")
message.write("Стрелки/WASD — ехать. Лови преступников, не сбивай пешеходов!",
              align="center", font=("Arial", 16, "bold"))

# --- состояние клавиш ---
speed_up = False
speed_down = False
turn_left = False
turn_right = False


def press_up():
    global speed_up
    speed_up = True


def release_up():
    global speed_up
    speed_up = False


def press_down():
    global speed_down
    speed_down = True


def release_down():
    global speed_down
    speed_down = False


def press_left():
    global turn_left
    turn_left = True


def release_left():
    global turn_left
    turn_left = False


def press_right():
    global turn_right
    turn_right = True


def release_right():
    global turn_right
    turn_right = False


def respawn(t):
    """Перенести черепашку далеко от игрока."""
    while True:
        x = random.randint(-int(half_w) + 30, int(half_w) - 30)
        y = random.randint(-int(half_h) + 30, int(half_h) - 30)
        if ((player.xcor() - x) ** 2 + (player.ycor() - y) ** 2) ** 0.5 > 200:
            t.goto(x, y)
            t.setheading(random.randint(0, 359))
            break


def bounce(t):
    """Отскок от стен."""
    x, y = t.position()
    h = t.heading()
    if x >= half_w - 10 or x <= -half_w + 10:
        t.setheading(180 - h)
        t.setx(max(-half_w + 10, min(half_w - 10, x)))
    if y >= half_h - 10 or y <= -half_h + 10:
        t.setheading(-h)
        t.sety(max(-half_h + 10, min(half_h - 10, y)))


def move_player():
    if turn_left:
        player.setheading(player.heading() + TURN_SPEED)
    if turn_right:
        player.setheading(player.heading() - TURN_SPEED)
    if speed_up:
        player.forward(CAR_SPEED)
    if speed_down:
        player.backward(CAR_SPEED * 0.6)
    x, y = player.position()
    player.goto(max(-half_w + 12, min(half_w - 12, x)),
                max(-half_h + 12, min(half_h - 12, y)))


def move_criminals():
    px, py = player.position()
    for c in criminals:
        cx, cy = c.position()
        dist = ((px - cx) ** 2 + (py - cy) ** 2) ** 0.5
        if dist < FLEE_DISTANCE:
            angle_to_player = random.uniform(0, 0)
            import math as _m
            angle_to_player = _m.degrees(_m.atan2(py - cy, px - cx))
            c.setheading(angle_to_player + 180 + random.uniform(-15, 15))
        elif random.random() < 0.03:
            c.setheading(c.heading() + random.uniform(-30, 30))
        c.forward(CRIMINAL_SPEED)
        bounce(c)


def move_pedestrians():
    for p in pedestrians:
        if random.random() < 0.05:
            p.setheading(p.heading() + random.uniform(-40, 40))
        p.forward(PEDESTRIAN_SPEED)
        bounce(p)


def flash(text, color):
    global flash_timer
    message.clear()
    message.color(color)
    message.goto(0, 40)
    message.write(text, align="center", font=("Arial", 18, "bold"))
    flash_timer = 50


def show_game_over():
    global high_score
    if score > high_score:
        high_score = score
    message.clear()
    message.color("dark red")
    message.goto(0, 0)
    message.write(
        "ИГРА ОКОНЧЕНА!\n"
        "Очки: {}   Рекорд: {}\n"
        "Нажми ПРОБЕЛ, чтобы начать заново".format(score, high_score),
        align="center", font=("Arial", 22, "bold"))


def check_collisions():
    global score, lives, hit_cooldown, game_over
    for c in criminals:
        if player.distance(c) < CATCH_DISTANCE:
            score += 1
            respawn(c)
            flash("ПОИМАН! +1 очко", "dark green")
    if hit_cooldown > 0:
        hit_cooldown -= 1
    else:
        for p in pedestrians:
            if player.distance(p) < HIT_DISTANCE:
                lives -= 1
                hit_cooldown = 60
                respawn(p)
                if lives <= 0:
                    game_over = True
                    show_game_over()
                else:
                    flash("Осторожно, пешеход! Жизней: {}".format(lives), "red")
                break


def blink_siren():
    siren.goto(player.xcor(), player.ycor() + 22)
    if (frame // 10) % 2 == 0:
        siren.color("red")
    else:
        siren.color("blue")


def update_hud():
    hud.clear()
    best = max(high_score, score)
    hud.color("black")
    hud.goto(-half_w + 5, half_h - 5)
    hud.write("Очки: {}   Рекорд: {}   Жизни: {}".format(score, best, lives),
              font=("Arial", 14, "bold"))


def restart():
    global score, lives, game_over, high_score
    if not game_over:
        return
    score = 0
    lives = START_LIVES
    game_over = False
    message.clear()
    player.goto(0, 0)
    player.setheading(90)
    for c in criminals:
        respawn(c)
    for p in pedestrians:
        respawn(p)


def game_loop():
    global frame, flash_timer
    if not game_over:
        move_player()
        move_criminals()
        move_pedestrians()
        check_collisions()
        blink_siren()
        update_hud()
        if flash_timer > 0:
            flash_timer -= 1
            if flash_timer == 0:
                message.clear()
    screen.update()
    screen.ontimer(game_loop, GAME_SPEED_MS)


screen.listen()
screen.onkeypress(press_up, "Up")
screen.onkeypress(press_up, "w")
screen.onkeyrelease(release_up, "Up")
screen.onkeyrelease(release_up, "w")
screen.onkeypress(press_down, "Down")
screen.onkeypress(press_down, "s")
screen.onkeyrelease(release_down, "Down")
screen.onkeyrelease(release_down, "s")
screen.onkeypress(press_left, "Left")
screen.onkeypress(press_left, "a")
screen.onkeyrelease(release_left, "Left")
screen.onkeyrelease(release_left, "a")
screen.onkeypress(press_right, "Right")
screen.onkeypress(press_right, "d")
screen.onkeyrelease(release_right, "Right")
screen.onkeyrelease(release_right, "d")
screen.onkey(restart, "space")

game_loop()
screen.mainloop()

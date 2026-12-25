# Name: Dennis Yeboah
# Project: Space Invaders (improved version)
# Made with Python and Pygame Zero
#
# Left and right arrows to move, space to shoot

import random
import sys

# Game window dimensions
WIDTH = 800
HEIGHT = 600
TITLE = "Space Invaders"

WHITE = (255, 255, 255)

background = Actor("background", (400, 300))
ship = Actor("player", (400, 560))

# Game variables
enemies = []
player_bullets = []
enemy_bullets = []
enemy_rows = 4
enemy_per_row = 10
enemy_direction = 1    # 1 moves right, -1 moves left
shoot_ready = True     # False until the space bar is released
safe_time = 0          # frames where the ship can't be hit again
score = 0
best_score = 0
lives = 3
level = 1
state = "menu"         # menu, instruction, play or end

# Buttons
start = Actor("start", (400, 230))
options = Actor("options", (400, 360))
quit1 = Actor("quit1", (400, 490))
replay = Actor("replay", (400, 480))
back = Actor("back", (400, 510))


def create_enemies():
    """Make a new wave of aliens and clear old bullets."""
    global enemy_direction
    enemies.clear()
    player_bullets.clear()
    enemy_bullets.clear()
    enemy_direction = 1
    for row in range(enemy_rows):
        for i in range(enemy_per_row):
            enemies.append(Actor("enemy1", (50 + i * 65, 70 + row * 50)))


def enemy_speed():
    """The aliens get faster each level, up to a limit."""
    return min(1 + level, 6)


def lose_life():
    global lives, safe_time, state, best_score
    if safe_time > 0:
        return
    sounds.explosion.play()
    lives -= 1
    safe_time = 90
    if lives == 0:
        best_score = max(best_score, score)
        state = "end"
        sounds.brass.play()


def move_ship():
    if keyboard.left:
        ship.x = max(ship.x - 6, 30)
    if keyboard.right:
        ship.x = min(ship.x + 6, WIDTH - 30)


def shoot():
    global shoot_ready
    if keyboard.space and shoot_ready:
        sounds.laser.play()
        player_bullets.append(Actor("bullet", ship.pos))
        shoot_ready = False   # one bullet for each press
    if not keyboard.space:
        shoot_ready = True

    # Only the lowest aliens shoot, and more often at higher levels
    if enemies and random.randint(1, max(100 - level * 10, 40)) == 1:
        lowest = max(enemy.y for enemy in enemies)
        shooter = random.choice([enemy for enemy in enemies if enemy.y == lowest])
        enemy_bullets.append(Actor("laser", shooter.pos))


def move_enemies():
    global enemy_direction
    for enemy in enemies:
        enemy.x += enemy_speed() * enemy_direction

    # When one alien touches the side, they all turn around and drop down
    hit_right = enemy_direction == 1 and any(enemy.right >= WIDTH for enemy in enemies)
    hit_left = enemy_direction == -1 and any(enemy.left <= 0 for enemy in enemies)
    if hit_right or hit_left:
        enemy_direction = -enemy_direction
        for enemy in enemies:
            enemy.y += 15


def move_bullets():
    global score
    for bullet in player_bullets[:]:
        bullet.y -= 8
        if bullet.y < 0:
            player_bullets.remove(bullet)
            continue
        for enemy in enemies:
            if bullet.colliderect(enemy):
                sounds.eep1.play()
                score += 1
                enemies.remove(enemy)
                player_bullets.remove(bullet)
                break

    for bullet in enemy_bullets[:]:
        bullet.y += 5
        if bullet.y > HEIGHT:
            enemy_bullets.remove(bullet)
        elif bullet.colliderect(ship):
            enemy_bullets.remove(bullet)
            lose_life()


def check_enemies():
    global level
    # If the aliens reach the ship, lose one life and start the wave again
    if any(enemy.bottom >= ship.top for enemy in enemies):
        lose_life()
        create_enemies()
    # Next level when every alien is gone
    if not enemies:
        level += 1
        create_enemies()


def update():
    global safe_time
    if state != "play":
        return
    if safe_time > 0:
        safe_time -= 1
    move_ship()
    shoot()
    move_enemies()
    move_bullets()
    if state == "play":
        check_enemies()


def write(text, x, y, size=30):
    """Draw white text centred on a point."""
    screen.draw.text(text, center=(x, y), color=WHITE, fontsize=size)


def draw():
    screen.clear()
    background.draw()

    if state == "menu":
        write("Space Invaders", 400, 100, 90)
        start.draw()
        options.draw()
        quit1.draw()

    if state == "instruction":
        write("How to play", 400, 80, 70)
        write("Move: left and right arrow keys", 400, 180, 34)
        write("Shoot: space bar", 400, 230, 34)
        write("Dodge the lasers. You have 3 lives.", 400, 280, 34)
        write("Clear every alien to reach the next level.", 400, 330, 34)
        write("Don't let them reach your ship!", 400, 380, 34)
        back.draw()

    if state == "play":
        # The ship blinks for a moment after it is hit
        if safe_time % 10 < 5:
            ship.draw()
        for thing in enemies + player_bullets + enemy_bullets:
            thing.draw()
        write("Score: " + str(score), 80, 22)
        write("Level: " + str(level), 400, 22)
        write("Lives: " + str(lives), 720, 22)

    if state == "end":
        write("Game over", 400, 130, 90)
        write("Score: " + str(score), 400, 240, 60)
        write("Level: " + str(level), 400, 300, 45)
        write("Best: " + str(best_score), 400, 350, 45)
        replay.draw()


def start_game():
    global state, score, lives, level, safe_time
    state = "play"
    score = 0
    lives = 3
    level = 1
    safe_time = 0
    ship.x = 400
    create_enemies()


def on_mouse_down(pos):
    global state
    # Only check the buttons that are on the screen right now
    if state == "menu":
        if start.collidepoint(pos):
            start_game()
        elif options.collidepoint(pos):
            state = "instruction"
        elif quit1.collidepoint(pos):
            sys.exit()
    elif state == "instruction":
        if back.collidepoint(pos):
            state = "menu"
    elif state == "end":
        if replay.collidepoint(pos):
            state = "menu"

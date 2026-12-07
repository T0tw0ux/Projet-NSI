
# Avant de commencer, veuillez a mettre la résolution de l'écran a 1920x1080p
import pygame
pygame.init()

# Fenetre
pygame.display.set_caption("Pix'l")
screen = pygame.display.set_mode((1600, 900))
clock = pygame.time.Clock()

# Variables du personnage
x = 775
y = 800

player_width = 50
player_height = 50

velocity_x = 0
velocity_y = 0

speed = 5
gravity = 0.3
jump_force = -9

on_ground = False

# Position d'arrivé
player_end_1 = pygame.Rect(1525, 240, 50, 100)
player_end_2 = pygame.Rect(1450, 300, 50, 100)

# Dash locked
dash_unlocked = False
dash_available = False

dash_speed = 15
dash_duration = 10
is_dashing = False
dash_direction = 0
dash_timer = 0

# wall jump et wall slide
wall_jump_unlocked = False

wall_sliding = False
wall_side = 0

wall_slide_speed = 2

wall_jump_force_x = 4
wall_jump_force_y = -9
wall_jump_timer = 12

# Salle actuelle
current_room = 1

player_start_1 = (775, 800)
player_start_2 = (100, 800)

level_finished = False

# Mur
walls_room_1 = [
    pygame.Rect(1550, 250, 75, 600)
]

walls_room_2 = [
    pygame.Rect(700, 500, 40, 350)
]

# Terrain
ground = pygame.Rect(0, 850, 1600, 50)

platforms_room_1 = [
    # Parcours principal
    pygame.Rect(130, 770, 110, 15),
    pygame.Rect(300, 690, 90, 15),
    pygame.Rect(130, 610, 100, 15),

    # Grande branche
    pygame.Rect(420, 500, 190, 18),

    # Petit détour facultatif
    pygame.Rect(900, 650, 100, 15),
    pygame.Rect(1080, 560, 90, 15),

    # Dernière ascension
    pygame.Rect(920, 430, 110, 15),
    pygame.Rect(1250, 350, 100, 15),
    pygame.Rect(1515, 240, 110, 15)
]

platforms_room_2 = [
    pygame.Rect(250, 760, 120, 15),
    pygame.Rect(450, 650, 100, 15),
    pygame.Rect(650, 550, 150, 18),
    pygame.Rect(950, 630, 100, 15),
    pygame.Rect(1100, 530, 100, 15),
    pygame.Rect(1300, 400, 130, 18)
]

#camera
camera_x = 0
world_width = 3200

# Boucle du jeu
running = True

while running:

    screen.fill((20, 35, 25))

    # Evenements
    jump_requested = False

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Saut
            if event.key == pygame.K_SPACE:
                jump_requested = True

            # Dash droite
            if event.key == pygame.K_e:
                if dash_unlocked and dash_available and not is_dashing:
                    is_dashing = True
                    dash_direction = 1
                    dash_timer = dash_duration
                    dash_available = False

            # Dash gauche
            if event.key == pygame.K_a:
                if dash_unlocked and dash_available and not is_dashing:
                    is_dashing = True
                    dash_direction = -1
                    dash_timer = dash_duration
                    dash_available = False

    # Selection de la salle
    if current_room == 1:
        current_platforms = platforms_room_1
        current_walls = walls_room_1
        current_end = player_end_1
    else:
        current_platforms = platforms_room_2
        current_walls = walls_room_2
        current_end = player_end_2

    # Touches maintenues
    keys = pygame.key.get_pressed()

    if is_dashing:
        velocity_x = dash_speed * dash_direction
        velocity_y = 0

        dash_timer -= 1

        if dash_timer <= 0:
            is_dashing = False

    elif wall_jump_timer > 0:
        wall_jump_timer -= 1

    else:
        if keys[pygame.K_RIGHT]:
            velocity_x = speed
        elif keys[pygame.K_LEFT]:
            velocity_x = -speed
        else:
            velocity_x = 0

    # Deplacement horizontal
    x += velocity_x
    x = max(0, min(x, 1550))

    player_rect = pygame.Rect(x, y, player_width, player_height)

    # Collision avec les murs
    wall_side = 0

    for wall in current_walls:

        if player_rect.colliderect(wall):

            if velocity_x > 0:
                x = wall.left - player_width
                wall_side = 1

            elif velocity_x < 0:
                x = wall.right
                wall_side = -1

            player_rect.x = x

    # Detection du contact avec un mur
    for wall in current_walls:

        vertical_overlap = (
            player_rect.bottom > wall.top
            and player_rect.top < wall.bottom
        )

        if vertical_overlap:

            if abs(player_rect.right - wall.left) <= 1:
                if keys[pygame.K_d]:
                    wall_side = 1

            elif abs(player_rect.left - wall.right) <= 1:
                if keys[pygame.K_q]:
                    wall_side = -1

    # Wall Slide
    wall_sliding = (
        wall_jump_unlocked
        and wall_side != 0
        and not on_ground
        and not is_dashing
        and velocity_y > 0
    )

    if wall_sliding:
        velocity_y = min(velocity_y, wall_slide_speed)

    # Wall Jump
    if jump_requested:

        if wall_sliding and wall_jump_unlocked:

            velocity_x = -wall_side * wall_jump_force_x
            velocity_y = wall_jump_force_y

            wall_sliding = False
            wall_jump_timer = 12

            on_ground = False

        elif on_ground and not is_dashing:

            velocity_y = jump_force
            on_ground = False

    # Gravite et collisions
    previous_bottom = y + player_height
    was_on_ground = on_ground

    if is_dashing:
        velocity_y = 0
    else:
        y += velocity_y
        velocity_y += gravity

    on_ground = False

    player_rect = pygame.Rect(x, y, player_width, player_height)

    # Sol + plateformes
    all_platforms = [ground] + current_platforms

    for platform in all_platforms:

        if (
            velocity_y >= 0
            and previous_bottom <= platform.top
            and player_rect.bottom >= platform.top
            and player_rect.right > platform.left
            and player_rect.left < platform.right
        ):

            y = platform.top - player_height
            velocity_y = 0
            on_ground = True

            # Recharge du dash a l'atterrissage
            if not was_on_ground and dash_unlocked:
                dash_available = True

            break

    # Limites de la salle
    if y > 900:

        if current_room == 1:
            x, y = player_start_1
        else:
            x, y = player_start_2

        velocity_x = 0
        velocity_y = 0

        on_ground = False
        is_dashing = False
        wall_sliding = False

    # Arrivé
    player_rect = pygame.Rect(x, y, player_width, player_height)

    if player_rect.colliderect(current_end):

        if current_room == 1:

            current_room = 2

            x, y = player_start_2

            velocity_x = 0
            velocity_y = 0

            on_ground = False
            is_dashing = True
            dash_unlocked = True
            wall_sliding = False

            wall_jump_unlocked = True

            wall_jump_timer = 0

            camera_x = 0

        elif current_room == 2:
            level_finished = True

    #mouvement de la caméra
    target_camera = max(0, x - 1550)

    camera_x += (target_camera - camera_x) * 0.1

    # Dessin du terrain
    if current_room == 1:
        screen.fill((20, 35, 25))
    else:
        screen.fill((30, 25, 35))

    pygame.draw.rect(screen, (70, 110, 65), ground)

    for platform in current_platforms:
        screen_rect = platform.move(-camera_x, 0)
        pygame.draw.rect(screen, (100, 160, 100), screen_rect)

    for wall in current_walls:
        screen_rect = wall.move(-camera_x, 0)
        pygame.draw.rect(screen, (150, 70, 70), screen_rect)

    pygame.draw.rect(
        screen,
        (0, 255, 0),
        current_end.move(-camera_x, 0)
    )

    # Dessin du personnage
    pygame.draw.rect(
        screen,
        (255, 0, 0),
        (x - camera_x, y, player_width, player_height)
    )

    if level_finished:
        font = pygame.font.SysFont(None, 80)
        finish_text = font.render(
            "NIVEAU TERMINE !",
            True,
            (255, 255, 255)
        )
        screen.blit(finish_text, (500, 400))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

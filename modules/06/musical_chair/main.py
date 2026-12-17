import pygame
import time
from pathlib import Path

# pygame setup
pygame.init()

# Initialize screen size
# Grab connected HDMI screen's native resolution 
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
print(f"Screen dimensions: {WIDTH}X{HEIGHT}")

# Start game clock 
clock = pygame.time.Clock()
running = True
# frame rate?
dt = 0

# Image setup
bg_image_path = Path("assets") / "images" / "background_piano.png"
bg_image = pygame.image.load(bg_image_path)
bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))

# Note size depends on y-coordinate multiplied by some scaling factor
NOTE_SIZE_SCALING_FACTOR = .04
NOTE_SPEED_SCALING_FACTOR = .009

#initialize notes
# Note 1
NOTE1_ORIGIN_X = screen.get_width() / 2 # Starting x-coordinate of note
NOTE1_ORIGIN_Y = 500 # Starting y-coordinate of note
#NOTE1_INITIAL_RADIUS = 10 # Initial radius of note
note1_pos = pygame.Vector2(NOTE1_ORIGIN_X + 10 , NOTE1_ORIGIN_Y) # Define note object
note1_radius = 8 + ((note1_pos.y - NOTE1_ORIGIN_Y) * NOTE_SIZE_SCALING_FACTOR) # variable radius of note (increases as moves down screen)
note1_color = "white" # Default color of note
note1_path = path = (NOTE1_ORIGIN_X , NOTE1_ORIGIN_Y), (NOTE1_ORIGIN_X + 20, HEIGHT + note1_radius + 50) # Path of note as list of coordinates
note1_target_index = 1 # Index of target coordinate (next in path)
note1_speed = 0.2 + ((note1_pos.y-NOTE1_ORIGIN_Y) * NOTE_SPEED_SCALING_FACTOR) # Speed note travels scales by y position

# # Note 2
# note2_pos = pygame.Vector2(screen.get_width() / 2 + 10, 400)
# note2_radius = 10
# note1_color = "white"
# note1_path = path = [screen.get_width() / 2 , 400, (500, 100)]

TIMING_BAR_HEIGHT = int(HEIGHT * .85)

# returns true if note is touching timing bar
def on_bar(note_pos, note_radius):
    return (note_pos.y - note_radius < TIMING_BAR_HEIGHT and note_pos.y + note_radius > TIMING_BAR_HEIGHT)

while (running):
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                print("Spacebar tapped!")
                if on_bar(note1_pos, note1_radius):
                    note1_color = "green"
                else:
                    note1_color = "red"

            else: 
                print("Press spcaebar to play note!")
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                print("Spacebar released!")
                note1_color = "white"



    # Draw background image
    screen.blit(bg_image, (0, 0))


    # Define path of note1
    if note1_target_index < len(path):
        note1_target = pygame.math.Vector2(path[note1_target_index])
        
        # Move directly toward the target without overshooting
        note1_pos.move_towards_ip(note1_target, note1_speed)

        # Advance to the next waypoint once reached
        if note1_pos.distance_to(note1_target) < 1:
            note1_target_index += 1

    # Draw note1
    pygame.draw.circle(screen, note1_color, note1_pos, note1_radius)
    if (note1_pos.y > HEIGHT + note1_radius + 10):
        note1_pos.x = NOTE1_ORIGIN_X
        note1_pos.y = NOTE1_ORIGIN_Y

    # Update position and size of note
    #note1_pos.y += 300 * dt
    note1_radius = note1_pos.y * NOTE_SIZE_SCALING_FACTOR
    note1_speed = note1_pos.y * NOTE_SPEED_SCALING_FACTOR

    # Draw timing bar
    pygame.draw.line(screen, "white", (0, TIMING_BAR_HEIGHT), (WIDTH, TIMING_BAR_HEIGHT), width=10)
    
    # Refresh the screen with new contents
    pygame.display.flip()

    # limits FPS to 60
    # dt is delta time in seconds since last frame, used for framerate-independent physics like speed of note
    dt = clock.tick(60)/1000

pygame.quit()
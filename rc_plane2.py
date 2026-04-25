import pygame 
import random
import pandas as pd
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RC Plane Simulator")

# Colors
WHITE = (255, 255, 255)
SKY_BLUE = (0, 191, 255)  # Sky Blue
GREY = (169, 169, 169)  # Runway
GREEN = (34, 139, 34)   # Grass
BLACK = (0, 0, 0)
RED = (255, 0, 0)  # Crash fence

# FPS
clock = pygame.time.Clock()
FPS = 30

# Runway dimensions
RUNWAY_HEIGHT = HEIGHT - 50
RUNWAY_WIDTH = WIDTH

# Aircraft dimensions
AIRCRAFT_WIDTH = 90
AIRCRAFT_HEIGHT = 40

# Fonts
font_large = pygame.font.Font(None, 74)
font_small = pygame.font.Font(None, 36)

# Aircraft class
class Aircraft:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = 100
        self.width = AIRCRAFT_WIDTH
        self.height = AIRCRAFT_HEIGHT
        self.speed = 0
        self.velocity = 0
        self.landed = False
        self.landing_gear_down = False
        self.angle = 0  # The rotation angle for the side view
        self.nose_angle = 0  # New attribute for nose angle
        self.path_data = []  # To store flight path data
        self.flight_data = pd.DataFrame(columns=["Time", "Speed", "Altitude"])  # DataFrame for flight data

    def update(self, dt):
        if not self.landed:
            # Update speed and position
            self.speed += 0.1  # Gradually increase speed during flight
            self.x += self.speed * dt  # Horizontal movement
            self.y += self.velocity * dt  # Vertical movement (altitude control)

            # Simulate drag by gradually slowing the plane
            self.speed *= 0.99  # Applying drag

            # Handle rotation angle
            self.angle = min(self.velocity * 2, 90)
            self.nose_angle = max(min(self.nose_angle, 15), -15)  # Limit nose angle

            # Path data for graphing
            self.path_data.append({"Time": pygame.time.get_ticks() / 1000, "Speed": self.speed, "Altitude": self.y})

            # Update flight data
            new_data = pd.DataFrame([{
                "Time": pygame.time.get_ticks() / 1000,
                "Speed": self.speed,
                "Altitude": self.y
            }])
            self.flight_data = pd.concat([self.flight_data, new_data], ignore_index=True)

            # Check for landing
            if self.y >= RUNWAY_HEIGHT - self.height:
                self.y = RUNWAY_HEIGHT - self.height
                self.landed = True
                self.speed = 0

    def render(self):
        # Aircraft body (fuselage shape)
        body_color = (0, 100, 255)
        wing_color = WHITE

        # Rotation for the side view (plane rotates while landing)
        rotated_plane = pygame.Surface((self.width * 2, self.height * 2), pygame.SRCALPHA)
        rotated_plane.fill((0, 0, 0, 0))  # Transparent background for rotation

        # Body
        pygame.draw.polygon(rotated_plane, body_color, [
            (self.width // 2, self.height),  # Nose
            (self.width + self.width // 2, self.height + self.height // 2),  # Back top
            (self.width // 2, self.height + self.height),  # Tail bottom
            (self.width // 2 - self.width, self.height + self.height // 2)  # Back bottom
        ])

        # Wings
        pygame.draw.polygon(rotated_plane, wing_color, [
            (self.width // 2 - self.width // 2, self.height + self.height // 2),  # Wing left
            (self.width + self.width // 2, self.height + self.height // 2),  # Wing right
            (self.width // 2, self.height + self.height // 4)  # Wing tip
        ])

        # Tail
        pygame.draw.polygon(rotated_plane, wing_color, [
            (self.width // 2, self.height + self.height),  # Tail base
            (self.width + self.width // 3, self.height + self.height + 10),  # Tail right tip
            (self.width // 2 - self.width // 3, self.height + self.height + 10)  # Tail left tip
        ])

        # Landing gear
        if self.landing_gear_down:
            pygame.draw.rect(rotated_plane, BLACK, (self.width // 2 - 15, self.height + self.height, 10, 10))  # Left gear
            pygame.draw.rect(rotated_plane, BLACK, (self.width // 2 + 5, self.height + self.height, 10, 10))  # Right gear

        # Rotating the plane based on the current angle and nose angle
        rotated_plane = pygame.transform.rotate(rotated_plane, self.angle + self.nose_angle)

        # Blit the rotated plane onto the screen at the current position
        screen.blit(rotated_plane, (self.x - rotated_plane.get_width() // 2, self.y - rotated_plane.get_height() // 2))

    # Control methods
    def move_up(self):
        self.velocity -= 0.7 # Upward motion (climbing)

    def move_down(self):
        self.velocity += 1.0  # Downward motion (descending)

    def move_left(self):
        self.x -= 5  # Move the plane left

    def move_right(self):
        self.x += 5  # Move the plane right

    def move_forward(self):
        self.speed += 1.2  # Accelerate the plane

    def move_backward(self):
        self.speed -= 0.5  # Slow down or reverse the plane

    def pitch_up(self):
        self.nose_angle += 3  # Tilt nose up

    def pitch_down(self):
        self.nose_angle -= 3 # Tilt nose down
# Bird class for obstacles
# Bird class for obstacles
class Bird:
    def __init__(self, speed):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT // 2)
        self.size = random.randint(5, 10)  # Increase size for more prominent bird
        self.speed = speed

    def update(self):
        self.x -= self.speed  # Move towards the plane
        if self.x < 0:
            self.x = WIDTH
            self.y = random.randint(0, HEIGHT // 2)  # Reset position

    def render(self):
        # Draw a side view of the crow (Angry Birds style)
        # Body
        pygame.draw.circle(screen, BLACK, (self.x, self.y), self.size)  # Circular body
        # Head
        pygame.draw.circle(screen, BLACK, (self.x + self.size // 2, self.y - self.size // 2), self.size // 2)
        # Beak pointing towards the plane (left direction)
        pygame.draw.polygon(screen, (255, 165, 0), [
            (self.x - self.size // 2, self.y - self.size // 2),
            (self.x - self.size // 2 - 10, self.y - self.size // 4),
            (self.x - self.size // 2, self.y)
        ])
        # Eyes
        pygame.draw.circle(screen, (255, 255, 255), (self.x + self.size // 3, self.y - self.size // 3), 5)
        pygame.draw.circle(screen, (0, 0, 0), (self.x + self.size // 3, self.y - self.size // 3), 2)  # Pupil

    def check_collision(self, aircraft):
        return (
            self.x < aircraft.x + aircraft.width and
            self.x + self.size > aircraft.x and
            self.y < aircraft.y + aircraft.height and
            self.y + self.size > aircraft.y
        )


# Cloud class for moving clouds
class Cloud:
    def __init__(self, speed):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT // 3)
        self.size = random.randint(100, 200)
        self.speed = speed

    def update(self, aircraft_speed):
        self.x -= aircraft_speed * self.speed  # Clouds move based on aircraft speed
        if self.x < -self.size:
            self.x = WIDTH  # Reset cloud position when it goes off-screen

    def render(self):
        # Draw multiple ellipses to form a fluffy cloud
        for i in range(3):  # Adding more ellipses for a fluffy effect
            pygame.draw.ellipse(screen, WHITE, 
                                (self.x + i * 40, self.y + random.randint(-10, 10), self.size, 50))

# Intro screen function 
def intro_screen():
    running = True
    while running:
        screen.fill(SKY_BLUE)  # Sky background

        # Title
        title_text = font_large.render("RC Plane Simulator", True, BLACK)
        screen.blit(title_text, (WIDTH // 2 - 200, HEIGHT // 2 - 100))

        # Instructions
        instructions_text = font_small.render("Press SPACE to Start", True, BLACK)
        screen.blit(instructions_text, (WIDTH // 2 - 120, HEIGHT // 2))

        # Clouds
        for _ in range(5):
            cloud_x = random.randint(0, WIDTH)
            cloud_y = random.randint(0, HEIGHT // 3)
            pygame.draw.ellipse(screen, WHITE, (cloud_x, cloud_y, 100, 50))

        # Handling events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:  # Start the game when SPACE is pressed
                    running = False

        pygame.display.update()
        clock.tick(FPS)

# Main game loop
def game_loop():
    aircraft = Aircraft()
    birds = [Bird(random.uniform(1, 2)) for _ in range(3)]  # Adding some birds
    clouds = [Cloud(random.uniform(0.1, 0.3)) for _ in range(5)]  # Adding clouds
    running = True
    paused = False  # Pause state
    camera_x = 0  # Initialize camera position

    while running:
        screen.fill(SKY_BLUE)  # Sky blue background

        if not paused:
            aircraft.update(dt=1 / FPS)

            # Move the camera to follow the plane
            if aircraft.x > WIDTH - 100:  # If the plane is near the right edge
                camera_x = aircraft.x - WIDTH + 100  # Shift camera to the right

            # Render birds and check for collisions
            for bird in birds:
                bird.update()
                bird.render()
                if bird.check_collision(aircraft):
                    print("Collision with bird!")
                    running = False  # Stop the game loop on collision
                    game_over_screen("You hit a bird! Game Over.")
                    return

            # Check for successful landing and game over
            if aircraft.landed:
                running = False
                game_over_screen("Successful Landing! Game Over.")
                return

            # Render clouds
            for cloud in clouds:
                cloud.update(aircraft.speed)  # Clouds move based on aircraft speed
                cloud.render()

            # Render aircraft
            aircraft.render()

        # Render ground (Runway and grass)
        pygame.draw.rect(screen, GREY, (0 - camera_x, RUNWAY_HEIGHT, RUNWAY_WIDTH, 50))  # Runway
        pygame.draw.rect(screen, GREEN, (0 - camera_x, RUNWAY_HEIGHT + 50, RUNWAY_WIDTH, HEIGHT))  # Grass

        # Display pause message
        if paused:
            pause_text = font_large.render("Paused", True, BLACK)
            screen.blit(pause_text, (WIDTH // 2 - 100, HEIGHT // 2 - 50))

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and not paused:
                    aircraft.move_up()
                if event.key == pygame.K_DOWN and not paused:
                    aircraft.move_down()
                if event.key == pygame.K_LEFT and not paused:
                    aircraft.move_left()
                if event.key == pygame.K_RIGHT and not paused:
                    aircraft.move_right()
                if event.key == pygame.K_p:  # Pause the game
                    paused = not paused

        pygame.display.update()
        clock.tick(FPS)
def game_over_screen(message):
    running = True
    while running:
        screen.fill(SKY_BLUE)

        # Display message
        text = font_large.render(message, True, BLACK)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 50))

        # Instructions
        instructions = font_small.render("Press SPACE to Restart or ESC to Quit", True, BLACK)
        screen.blit(instructions, (WIDTH // 2 - instructions.get_width() // 2, HEIGHT // 2 + 50))

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:  # Restart game
                    game_loop()
                if event.key == pygame.K_ESCAPE:  # Quit game
                    pygame.quit()
                    sys.exit()

        pygame.display.update()
        clock.tick(FPS)

# Start game
intro_screen()
game_loop()
pygame.quit() 
sys.exit()
            
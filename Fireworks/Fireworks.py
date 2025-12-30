import pygame
import random
import math
import numpy as np

# initialize Pygame
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

# constants
WIDTH, HEIGHT = 800, 600
FPS = 60
GRAVITY = 0.15

# colours
BLACK = (0, 0, 0)
COLORS = [
    (255, 0, 0),      # Red
    (255, 165, 0),    # Orange
    (255, 255, 0),    # Yellow
    (0, 255, 0),      # Green
    (0, 255, 255),    # Cyan
    (0, 0, 255),      # Blue
    (255, 0, 255),    # Magenta
    (255, 255, 255),  # White
]

# create window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Firework")
clock = pygame.time.Clock()

# soundgeneration
def generate_explosion_sound():
    """Generates an explosion sound effect"""
    sample_rate = 22050
    duration = 0.4
    samples = int(sample_rate * duration)
    
    # white noise for explosion
    noise = np.random.uniform(-1, 1, samples)
    
    # Envelope (fast Attack, slow Decay)
    envelope = np.exp(-np.linspace(0, 8, samples))
    sound_wave = noise * envelope * 0.3
    
    # Stereo
    sound_wave = np.repeat(sound_wave.reshape(-1, 1), 2, axis=1)
    sound_wave = (sound_wave * 32767).astype(np.int16)
    
    sound = pygame.sndarray.make_sound(sound_wave)
    return sound

def generate_launch_sound():
    """generates a rocket launch sound (noise)"""
    sample_rate = 22050
    duration = 0.3
    samples = int(sample_rate * duration)
    
    # white noise for launch
    noise = np.random.uniform(-1, 1, samples)
    
    # Envelope (fast Attack, slow Decay)
    envelope = np.exp(-np.linspace(0, 5, samples))
    sound_wave = noise * envelope * 0.2
    
    # Stereo
    sound_wave = np.repeat(sound_wave.reshape(-1, 1), 2, axis=1)
    sound_wave = (sound_wave * 32767).astype(np.int16)
    
    sound = pygame.sndarray.make_sound(sound_wave)
    return sound
def generate_rain_sound():
    """generates a rain sound for special explosions"""
    sample_rate = 22050
    duration = 1.5  # more time for rain effect
    samples = int(sample_rate * duration)
    
    # soft noise
    noise = np.random.uniform(-0.4, 0.4, samples)
    
    # slow Envelope (slow rain dropping)
    attack_len = samples // 10
    plateau_len = samples // 5
    decay_len = samples - attack_len - plateau_len
    envelope = np.concatenate([
        np.linspace(0, 1, attack_len),      # fast Attack
        np.ones(plateau_len),                 # Plateau
        np.exp(-np.linspace(0, 3, decay_len))  # slow Decay
    ])
    sound_wave = noise * envelope * 0.15
    
    sound_wave = np.repeat(sound_wave.reshape(-1, 1), 2, axis=1)
    sound_wave = (sound_wave * 32767).astype(np.int16)
    
    sound = pygame.sndarray.make_sound(sound_wave)
    return sound

class Particle:
    def __init__(self, x, y, color, vx, vy):
        self.x = x
        self.y = y
        self.color = color
        self.vx = vx
        self.vy = vy
        self.life = 255
        self.fade = random.randint(2, 5)
        self.size = random.randint(2, 4)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += GRAVITY
        self.life -= self.fade
        self.vx *= 0.98  # air resistance
        self.vy *= 0.98
    
    def draw(self, screen):
        if self.life > 0:
            alpha = max(0, self.life)
            color = tuple(int(c * alpha / 255) for c in self.color)
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)
    
    def is_alive(self):
        return self.life > 0 and self.y < HEIGHT

class Rocket:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vy = random.uniform(-8, -15)  # different speeds for variety
        self.color = random.choice(COLORS)
        self.exploded = False
        self.target_y = random.randint(100, HEIGHT // 2)
    
    def update(self):
        if not self.exploded:
            self.y += self.vy
            self.vy += GRAVITY * 0.3
            
            # explosion trigger
            if self.y <= self.target_y or self.vy >= 0:
                self.exploded = True
                return self.explode()
        return []
    
    def explode(self):
        particles = []
        num_particles = random.randint(50, 100)
        explosion_type = random.choice(['circle', 'ring', 'willow'])
        
        # play explosion-sound
        if explosion_type == 'willow':
            rain_sound.play()
        else:
            explosion_sound.play()
        
        for _ in range(num_particles):
            if explosion_type == 'circle':
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(2, 8)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed
            elif explosion_type == 'ring':
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(5, 7)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed
            else:  # willow
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(1, 5)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed - 2
            
            color = self.color if random.random() > 0.3 else random.choice(COLORS)
            particles.append(Particle(self.x, self.y, color, vx, vy))
        
        return particles
    
    def draw(self, screen):
        if not self.exploded:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 3)
            for i in range(5):
                y_offset = i * 3
                alpha = 255 - i * 50
                color = tuple(int(c * alpha / 255) for c in self.color)
                pygame.draw.circle(screen, color, (int(self.x), int(self.y + y_offset)), 2)

# Mainloop
rockets = []
particles = []
running = True
launch_timer = 0

# Sounds initialise in first frame
explosion_sound = generate_explosion_sound()
launch_sound = generate_launch_sound()
rain_sound = generate_rain_sound()

while running:
    clock.tick(FPS)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # Launch a rocket when SPACEBAR is pressed
                x = random.randint(100, WIDTH - 100)
                rockets.append(Rocket(x, HEIGHT))
                if launch_sound:
                    launch_sound.play()
    
    # automatical rocket start
    launch_timer += 1
    if launch_timer > random.randint(20, 60):
        x = random.randint(100, WIDTH - 100)
        rockets.append(Rocket(x, HEIGHT))
        if launch_sound:
            launch_sound.play()
        launch_timer = 0
    
    # clear screen
    screen.fill(BLACK)
    
    # Update and draw rockets
    for rocket in rockets[:]:
        new_particles = rocket.update()
        particles.extend(new_particles)
        rocket.draw(screen)
        if rocket.exploded:
            rockets.remove(rocket)

    # actualize and draw particles 
    for particle in particles[:]:
        particle.update()
        particle.draw(screen)
        if not particle.is_alive():
            particles.remove(particle)
    
    # Display text
    font = pygame.font.SysFont('ocraextended', 36)
    text = font.render("Happy New Year!", True, (200, 200, 200))
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - text.get_height() // 2))
    
    font_small = pygame.font.Font(None, 24)
    hint = font_small.render("press SPACEBAR for more fireworks!", True, (150, 150, 150))
    screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 40))
    
    pygame.display.flip()

pygame.quit()
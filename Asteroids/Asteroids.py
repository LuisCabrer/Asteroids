import pygame
import pygame.math
import math
import sys
import random
import os

localResourcesPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Resources")

#############################
#  GameObject class
#  speed: linear velocity
#############################
class GameObject:
    def __init__(self, x, y, originalSurface, originalSize, rotationAngle=0, motionAngle=0, speed = 0, angularSpeed = 0):
        self.canRotate = True
        self.canTranslate = False
        self.center_pos = (x,y)
        self.angle = motionAngle  # angle of the motion vector
        self.rotationAngle = rotationAngle  # Rotation angle in degrees
        self.speed = speed
        self.angularSpeed = angularSpeed
        self.originalSize = originalSize        
        self.originalSurface = pygame.transform.scale(originalSurface, originalSize)
        self.surface = pygame.transform.rotate(self.originalSurface, self.rotationAngle-90)  

    def rotateclockwise(self, angle):
        if self.canRotate:
            self.rotationAngle -= angle
 
    ## move with constante speed
    def move(self):        
        if (self.canRotate):
            self.rotationAngle += self.angularSpeed

        if (self.canTranslate):
            self.center_pos = (self.center_pos[0] + self.speed * math.cos(math.radians(self.angle)), 
                               self.center_pos[1] - self.speed * math.sin(math.radians(self.angle)))  # Subtract because y increases downwards in Pygame 


    def draw(self, surface):        
        self.surface = pygame.transform.rotate(self.originalSurface, self.rotationAngle-90)  
        new_rect = self.surface.get_rect(center=self.center_pos)
        surface.blit(self.surface, new_rect.topleft)  # Draw the ship surface on the screen


##############################
# Ship class
###############################
class Ship(GameObject):
    def __init__(self, x, y, angle=0):
        super().__init__(x, y, loadedShipSurface, (126,87), angle)
        self.canTranslate = False  # Allow translation for the ship


#############################
#  Asteroid class
#############################
class Asteroid(GameObject):
    initialized = False

    def __init__(self, x, y, speed = 0, motionAngle=0, rotationAngle=0, angularSpeed = 0):
        ## initialize static variables only once
        if not Asteroid.initialized:
            Asteroid._loadedSurface = pygame.image.load(os.path.join(localResourcesPath, 'asteroid100.png')).convert_alpha()  # Class variable to hold the loaded fire bullet surface
            Asteroid.initialized = True
        ## initialize this instance
        super().__init__(x, y, Asteroid._loadedSurface, (100, 100), rotationAngle=rotationAngle, motionAngle=motionAngle, speed=speed, angularSpeed=angularSpeed)
        self.canTranslate = True 
        self.canRotate = True  # Allow rotation for the asteroid



#############################
#  Bullet class
#############################
class Bullet(GameObject):
    initialized = False

    def __init__(self, x, y, speed = 0, angle=0):
        ## initialize static variables only once
        if not Bullet.initialized:
            Bullet._loadedFireBulletSurface = pygame.image.load(os.path.join(localResourcesPath, 'firebullet.png')).convert_alpha()  # Class variable to hold the loaded fire bullet surface
            Bullet.initialized = True
        ## initialize this instance
        super().__init__(x, y, Bullet._loadedFireBulletSurface, (26, 60), rotationAngle=angle, motionAngle=angle, speed=speed)
        self.canTranslate = True 


class BulletManager:
    def __init__(self):
        self.bullets = []
        self.smokeFrames = 0
        self.smokeSurface = pygame.image.load(os.path.join(localResourcesPath, 'explosion_frame_4.png')).convert_alpha() 
        self.smokeSurface = pygame.transform.scale(self.smokeSurface, (100, 100))  # Resize the smoke surface
        self.shootTime = 0
        self.rechargeTime = 1000 # 1s delay between shots

    def add_bullet(self, bullet):
        self.currentTime = pygame.time.get_ticks()
        if (self.currentTime - self.shootTime) > self.rechargeTime:  
            self.bullets.append(bullet)
            shoot_sound.play()              
        else:
            ## start smoking effect
            self.smokeFrames = self.rechargeTime *60 // 1000

        self.shootTime = self.currentTime

    def update_bullets(self):
        for bullet in self.bullets:
            bullet.move()
            ##remove bullets that are out of the screen
            if (bullet.center_pos[0] < 0 or bullet.center_pos[0] > screenWidth or bullet.center_pos[1] < 0 or bullet.center_pos[1] > screenHeight):
                self.bullets.remove(bullet)

    def draw_bullets(self, surface):
        for bullet in self.bullets:
            bullet.draw(surface)

        ## Draw an indicator that tells us if we are ready to shoot again
        self.currentTime = pygame.time.get_ticks()
        if (self.currentTime - self.shootTime) > self.rechargeTime: 
            rectangleLength = 100
        else:
            rectangleLength =  (100* (self.currentTime - self.shootTime) //self.rechargeTime)

        readyToShootSurface = pygame.Surface((rectangleLength, 10), pygame.SRCALPHA)  # Create a transparent surface
        if rectangleLength == 100:
            readyToShootSurface.fill((0, 255, 0, 128))  # Fill it with a semi-transparent green color
        else:
            readyToShootSurface.fill((255,0,255,128))   # Fill it with a semi-transparent orange color

        surface.blit(readyToShootSurface, (screenWidth//2-50, screenHeight//2+100))  # Position the rectangle behind the bullet

   ## def start_smoking(self):
     ##   self.smokeFrames = 120  ## 2 seconds

    def draw_smoke(self, surface):        
        if (self.smokeFrames > 0):
            # Draw smoke effect behind the bullet
            smoke_pos = (screenWidth//2-50, screenHeight//2-50)  # Position the smoke behind the bullet
            surface.blit(self.smokeSurface, smoke_pos)
            self.smokeFrames -= 1  # Decrease the number of smoke frames left



class AsteroidManager:
    def __init__(self):
        self.asteroids = []
    def add_asteroid(self, asteroid):
        self.asteroids.append(asteroid)

    def add_randomAsteroid(self):
        ## Create a random asteroid on the edge of the screen

        i = pygame.time.get_ticks() % 4
        motionAngle=0

        if (i == 0):
            ## Create an asteroid on the left edge of the screen
            x = 0
            y = random.randint(0, screenHeight)
            motionAngle = random.randint(-45, 45)
        elif (i == 1):
            ## Create an asteroid on the right edge of the screen
            x = screenWidth
            y = random.randint(0, screenHeight)
            motionAngle = random.randint(135, 225)
        elif (i == 2):
            ## Create an asteroid on the top edge of the screen
            x = random.randint(0, screenWidth)
            y = 0
            motionAngle = random.randint(225, 315)
        else:
            ## Create an asteroid on the bottom edge of the screen
            x = random.randint(0, screenWidth)
            y = screenHeight
            motionAngle = random.randint(45, 135)

        newAsteroid = Asteroid(x, y, speed=2, motionAngle=motionAngle, rotationAngle=0, angularSpeed=random.uniform(-2, 2))
        self.asteroids.append(newAsteroid)

    def update_asteroids(self):
        for asteroid in self.asteroids:
            asteroid.move()
            ##remove asteroids that are out of the screen
            if (asteroid.center_pos[0] < -100 or asteroid.center_pos[0] > screenWidth +100 or asteroid.center_pos[1] < -100 or asteroid.center_pos[1] > screenHeight +100):
                self.asteroids.remove(asteroid)
    def draw_asteroids(self, surface):
        for asteroid in self.asteroids:
            asteroid.draw(surface)


class ObjectCollisionManager:
    ## Big explosions
    explosions = pygame.sprite.Group()
    asteroidsExploded = 0


    def __init__(self, bulletManager, asteroidManager):
        self.loadedExplosionSurface = pygame.image.load(os.path.join(localResourcesPath, 'explosion1.png')).convert_alpha()  # Load the ship image with transparency')
        self.loadedExplosionSurface = pygame.transform.scale(self.loadedExplosionSurface, (100,100))
        self.bulletManager = bulletManager
        self.asteroidManager = asteroidManager
        self.explosion = pygame.mixer.Sound(os.path.join(localResourcesPath, 'explosion-2759.wav'))  # Load the explosion sound effect)
        self.explosion.set_volume(0.2)  # Set the volume of the explosion sound effect

        self.shipExplosionLocation = (0,0)
        self.shipExploded = False

    def check_collisions(self):
        for bullet in self.bulletManager.bullets:
            for asteroid in self.asteroidManager.asteroids:

                ## Check for collision using bounding box
                dist_vec = pygame.math.Vector2(bullet.center_pos).distance_to(asteroid.center_pos)
                if dist_vec < 50:
                    self.bulletManager.bullets.remove(bullet)
                    self.asteroidManager.asteroids.remove(asteroid)
                    self.asteroidsExploded+=1
                    self.explosion.play()
                    self.explosions.add(Explosion(asteroid.center_pos, animation_path = os.path.join(localResourcesPath, 'debris_explosion.png'), animation_w=5, animation_h=2, frame_delay=20))
                    break

        ## check for collision between ship and asteroids
        ## only if the ship is not already exploded
        if not self.shipExploded:  
            for asteroid in self.asteroidManager.asteroids:
                ## Check if an asteroid collides with the ship
                dist_vec = pygame.math.Vector2(myShip.center_pos).distance_to(asteroid.center_pos)
                if dist_vec < 80:
                    self.shipExplosionLocation = myShip.center_pos
                    self.asteroidManager.asteroids.remove(asteroid)
                    # todo: play a different sound for the ship explosion
                    self.explosion.play()                    
                    self.explosions.add(Explosion(self.shipExplosionLocation, animation_path = os.path.join(localResourcesPath, 'explosion_sheet.png'), frame_delay=35))
                    self.shipExploded = True
                    break

    def draw_explosions(self, surface):
        self.explosions.update(dt)
        self.explosions.draw(screen)



# --- A simple reusable Explosion sprite ---
class Explosion(pygame.sprite.Sprite):
    initialized = False

    def __init__(self, pos, animation_path = os.path.join(localResourcesPath, 'explosion_sheet.png'), animation_w= 8, animation_h=8,  frame_delay=40, scale=None):
        super().__init__()
        if not Explosion.initialized:
            # --- Load and slice the sprite sheet ---
            COLS, ROWS = animation_w, animation_h          # your grid layout
            sheet = pygame.image.load(animation_path).convert_alpha()
        
            sheet_w, sheet_h = sheet.get_size()
            FRAME_W = sheet_w // COLS
            FRAME_H = sheet_h // ROWS

            self.frames = []
            for row in range(ROWS):
                for col in range(COLS):
                    rect = pygame.Rect(col * FRAME_W, row * FRAME_H, FRAME_W, FRAME_H)
                    frame = sheet.subsurface(rect).copy()
                    self.frames.append(frame)

        ## self.frames should be initialized now, so we can set up the instance variables
        if scale:
            self.frames = [pygame.transform.smoothscale(f, scale) for f in self.frames]
        self.frame_index = 0
        self.frame_delay = frame_delay   # ms per frame
        self.timer = 0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=pos)

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.frame_delay:
            self.timer = 0
            self.frame_index += 1
            if self.frame_index >= len(self.frames):
                self.kill()   # animation done, remove sprite
                return
            self.image = self.frames[self.frame_index]
            old_center = self.rect.center
            self.rect = self.image.get_rect(center=old_center)




# Initialize all imported pygame modules
pygame.init()

# Set up a simple 800x600 display window
screenWidth = 1600
screenHeight = 1200
score = 0

screen = pygame.display.set_mode((screenWidth, screenHeight))
       ##pygame.display.set_mode((screenWidth, screenHeight), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption("Asteroids")
clock = pygame.time.Clock()

## Load resources
loadedShipSurface = pygame.image.load(os.path.join(localResourcesPath, 'ship_1.png')).convert_alpha()  # Load the ship image with transparency')

pygame.mixer.init()

# Shooting sound
shoot_sound = pygame.mixer.Sound(os.path.join(localResourcesPath, 'firebullet.wav'))  # Load the shooting sound effect)
## lowe volume of shooting sound
shoot_sound.set_volume(0.2)

# Load background image
bg_surface = pygame.image.load(os.path.join(localResourcesPath, 'bg_space_seamless.png')).convert()
bg_surface = pygame.transform.scale(bg_surface, (screenWidth, screenHeight))
# Scrolling Variables
bg_y1 = 0
bg_y2 = -screenHeight
scroll_speed = 2  # Increase for faster movement, decrease for slower


#shrink shipSurfwace
shipAngle = 0  # Initial angle of the ship

fire = False

## create a ship on the center of the screen
myShip = Ship(screenWidth // 2, screenHeight // 2, 90)
myBullets = BulletManager()  # Create an instance of BulletManager to manage bullets
asteroidManager = AsteroidManager()  # Create an instance of AsteroidManager to manage asteroids
collisionManager = ObjectCollisionManager(myBullets, asteroidManager)  # Create an instance of ObjectCollisionManager
asteroid1 = None

## Load main Font
fontMain = pygame.font.Font(os.path.join(localResourcesPath, 'C64_Pro_Mono-STYLE.ttf'), 20)

## Play background music
pygame.mixer.music.load(os.path.join(localResourcesPath,"background.mp3"))
pygame.mixer.music.play(-1) 
pygame.mixer.music.set_volume(0.2)

# Main Game Loop
while True:
    dt = clock.tick(60)  # Limit the frame rate to 60 frames per second)

    ################
    #  Event handling (Input)
    ###############

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            print("key pressed" + str(event.key))
            print("ref pygame.constants.KSCAN_LEFT:" + str(pygame.constants.K_LEFT))
            print("key pressed" + str(event.key))

            if event.key == pygame.constants.K_SPACE:
                if not collisionManager.shipExploded:
                    fire = True
                    myBullets.add_bullet(Bullet(screenWidth // 2, screenHeight // 2, speed=10, angle=myShip.rotationAngle))  # Create a bullet instance
                    

            elif event.key == pygame.constants.K_RETURN and collisionManager.shipExploded:
                # Restart the game
                collisionManager.shipExploded = False
                collisionManager.asteroidsExploded = 0
                myBullets = BulletManager()
                asteroidManager = AsteroidManager()
                collisionManager = ObjectCollisionManager(myBullets, asteroidManager)
            elif event.key == pygame.constants.K_ESCAPE:
                # Quit the game
                pygame.quit()
                sys.exit()

    # Get the state of all keys
    keys = pygame.key.get_pressed()

    if keys[pygame.K_RIGHT]:
        print("Right arrow is being held down")
        myShip.rotateclockwise(2)

    elif keys[pygame.K_LEFT]:
        print("Left arrow is being held down")
        myShip.rotateclockwise(-2)

    ############################
    # Update game state
    ############################

    ## add a new asteroid every 2 seconds
    if pygame.time.get_ticks() % 1000 < 20:  # Check if 2 seconds have passed
        asteroidManager.add_randomAsteroid()

    if fire:
        myBullets.update_bullets()  # Update bullet positions

    asteroidManager.update_asteroids()  # Update asteroid positions

    collisionManager.check_collisions()  # Check for collisions

    ## Background updates
    bg_y1 += scroll_speed
    bg_y2 += scroll_speed
    if bg_y1 >= screenHeight:
        bg_y1 = -screenHeight
    if bg_y2 >= screenHeight:
        bg_y2 = -screenHeight

    #####################
    ## Now we draw all the elements
    #####################

    # Fill background with a nice blue color
    ##screen.fill((0, 0, 19))  # Dark blue color

    screen.blit(bg_surface, (0, bg_y1))
    screen.blit(bg_surface, (0, bg_y2))

    myBullets.draw_bullets(screen)  # Draw the bullets on the screen

    myBullets.draw_smoke(screen)

    # Draw the ship on top of the bullets so it looks like they are comign out of the ship
    if (not collisionManager.shipExploded):
        myShip.draw(screen)  # Draw the ship on the screen)

    asteroidManager.draw_asteroids(screen)  # Draw the asteroids on the screen

    collisionManager.draw_explosions(screen)  # Draw the explosions if collisions occurred

    ## Display the score
    score = collisionManager.asteroidsExploded * 100 # Each asteroid is 100 points
    text = fontMain.render("Score:  " + str(score), True, (255, 255, 255))  # White color
    text_rect = text.get_rect(center=(screenWidth -200 , 50 ))
    screen.blit(text, text_rect)

    if (collisionManager.shipExploded):       
        #  Display "Game Over" message
        font = pygame.font.Font(None, 74)
        text = font.render("Game Over", True, (255, 0, 0))  # Red color
        text_rect = text.get_rect(center=(screenWidth // 2, screenHeight // 2))
        screen.blit(text, text_rect)

        font = pygame.font.Font(None, 40)
        text = font.render("Press <Enter> to Restart, <Esc> to Quit", True, (255, 255, 255))  # Red color
        text_rect = text.get_rect(center=(screenWidth // 2, screenHeight // 2 + 50))

        screen.blit(text, text_rect)

    pygame.display.flip()

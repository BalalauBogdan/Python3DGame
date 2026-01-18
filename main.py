import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import random


class Game:
    def __init__(self):
        pygame.init()
        self.width = 1280
        self.height = 720
        self.screen = pygame.display.set_mode((self.width, self.height), DOUBLEBUF | OPENGL)
        pygame.display.set_caption("Python 3D Game")

        self.clock = pygame.time.Clock()
        self.running = True
        self.inGame = False
        self.gameOver = False

        self.playerPos = [0, 2, 0]
        self.playerVelocity = [0, 0, 0]
        self.yaw = 0
        self.pitch = 0
        self.mouseSensitivity = 0.2
        self.moveSpeed = 15
        self.jumpStrength = 10
        self.gravity = -20
        self.isJumping = False
        self.bobTime = 0

        self.health = 20
        self.maxHealth = 20
        self.voidLevel = -10
        self.voidDamageTimer = 0
        self.voidDamageInterval = 0.5
        self.isDead = False
        self.spawnPoint = [0, 2, 0]

        self.keys = {
            'w': False,
            'a': False,
            's': False,
            'd': False,
            'space': False
        }

        self.cubes = []
        self.generateWorld()

        self.enemies = []
        self.generateEnemies()

        self.canShoot = True
        self.shootCooldown = 0.3
        self.shootTimer = 0

        self.damageFlashTime = 0
        self.damageFlashDuration = 0.3

        self.enemyTexture = None

        self.muzzleFlashTime = 0
        self.muzzleFlashDuration = 0.1
        self.weaponRecoil = 0
        self.weaponRecoilRecovery = 10

        # Safe house
        self.safeHousePos = [20, 0, 20]
        self.safeHouseSize = [6, 5, 6]
        self.doorOpen = False
        self.doorCooldown = 0

        # Health button
        self.healthButtonCooldown = 0
        self.healthButtonUsed = False
        self.healthButtonResetTime = 30  # Seconds until button can be used again
        self.healthButtonMessageTime = 0
        self.healthButtonMessageDuration = 3  # Show message for 3 seconds

        # Particle system
        self.particles = []

        # Dynamic torch light
        self.torchLightEnabled = True
        self.torchFlicker = 0

        # Ground and building textures
        self.groundTexture = None
        self.buildingTexture = None

        self.initOpenGLProjection()

    def generateWorld(self):
        for i in range(10):
            x = random.uniform(-40, 40)
            z = random.uniform(-40, 40)
            width = random.uniform(2, 5)
            depth = random.uniform(2, 5)
            height = random.uniform(2, 8)
            r = random.uniform(0.6, 0.9)
            g = random.uniform(0.6, 0.9)
            b = random.uniform(0.6, 0.9)
            self.cubes.append({
                'pos': [x, height/2, z],
                'size': [width, height, depth],
                'color': [r, g, b]
            })

    def generateEnemies(self):
        for i in range(5):
            x = random.uniform(-40, 40)
            z = random.uniform(-40, 40)
            while math.sqrt(x**2 + z**2) < 10:
                x = random.uniform(-40, 40)
                z = random.uniform(-40, 40)

            enemyHeight = 2
            onCube = False
            yPos = enemyHeight / 2

            for cube in self.cubes:
                cx, cy, cz = cube['pos']
                w, h, d = cube['size']

                if (abs(x - cx) <= w/2 and abs(z - cz) <= d/2):
                    yPos = cy + h/2 + enemyHeight/2
                    onCube = True
                    break

            self.enemies.append({
                'pos': [x, yPos, z],
                'health': 100,
                'maxHealth': 100,
                'size': [1, enemyHeight, 1],
                'color': [0.8, 0.2, 0.2],
                'alive': True,
                'moveSpeed': 5,
                'attackRange': 2.5,
                'attackDamage': 3,
                'attackCooldown': 0.8,
                'attackTimer': 0,
                'velocity': 0,
                'onGround': onCube
            })

    def showMenu(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glDisable(GL_FOG)

        glColor3f(0.098, 0.098, 0.196)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(self.width, 0)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

        tempSurface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        font_title = pygame.font.Font(None, 74)
        font_button = pygame.font.Font(None, 48)

        title = font_title.render("Python 3D Game", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.width // 2, self.height // 2 - 100))

        start_text = font_button.render("Start Game", True, (255, 255, 255))
        start_rect = start_text.get_rect(center=(self.width // 2, self.height // 2))
        start_button_rect = pygame.Rect(start_rect.x - 20, start_rect.y - 10, start_rect.width + 40, start_rect.height + 20)

        quit_text = font_button.render("Quit Game", True, (255, 255, 255))
        quit_rect = quit_text.get_rect(center=(self.width // 2, self.height // 2 + 80))
        quit_button_rect = pygame.Rect(quit_rect.x - 20, quit_rect.y - 10, quit_rect.width + 40, quit_rect.height + 20)

        mouse_pos = pygame.mouse.get_pos()

        start_color = (50, 128, 50) if start_button_rect.collidepoint(mouse_pos) else (40, 100, 40)
        quit_color = (128, 50, 50) if quit_button_rect.collidepoint(mouse_pos) else (100, 40, 40)

        pygame.draw.rect(tempSurface, start_color, start_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), start_button_rect, 2, border_radius=10)

        pygame.draw.rect(tempSurface, quit_color, quit_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), quit_button_rect, 2, border_radius=10)

        tempSurface.blit(title, title_rect)
        tempSurface.blit(start_text, start_rect)
        tempSurface.blit(quit_text, quit_rect)

        textureData = pygame.image.tostring(tempSurface, "RGBA", True)

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, self.width, self.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, textureData)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glColor3f(1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 1)
        glVertex2f(0, 0)
        glTexCoord2f(1, 1)
        glVertex2f(self.width, 0)
        glTexCoord2f(1, 0)
        glVertex2f(self.width, self.height)
        glTexCoord2f(0, 0)
        glVertex2f(0, self.height)
        glEnd()

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

        glDeleteTextures([texture])
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)

        pygame.display.flip()

        return start_button_rect, quit_button_rect

    def showGameOverMenu(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glDisable(GL_FOG)

        glColor3f(0.1, 0.0, 0.0)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(self.width, 0)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

        tempSurface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        font_title = pygame.font.Font(None, 100)
        font_button = pygame.font.Font(None, 48)

        title = font_title.render("GAME OVER", True, (255, 50, 50))
        title_rect = title.get_rect(center=(self.width // 2, self.height // 2 - 100))

        restart_text = font_button.render("Restart Game", True, (255, 255, 255))
        restart_rect = restart_text.get_rect(center=(self.width // 2, self.height // 2))
        restart_button_rect = pygame.Rect(restart_rect.x - 20, restart_rect.y - 10, restart_rect.width + 40, restart_rect.height + 20)

        quit_text = font_button.render("Quit Game", True, (255, 255, 255))
        quit_rect = quit_text.get_rect(center=(self.width // 2, self.height // 2 + 80))
        quit_button_rect = pygame.Rect(quit_rect.x - 20, quit_rect.y - 10, quit_rect.width + 40, quit_rect.height + 20)

        mouse_pos = pygame.mouse.get_pos()

        restart_color = (50, 128, 50) if restart_button_rect.collidepoint(mouse_pos) else (40, 100, 40)
        quit_color = (128, 50, 50) if quit_button_rect.collidepoint(mouse_pos) else (100, 40, 40)

        pygame.draw.rect(tempSurface, restart_color, restart_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), restart_button_rect, 2, border_radius=10)

        pygame.draw.rect(tempSurface, quit_color, quit_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), quit_button_rect, 2, border_radius=10)

        tempSurface.blit(title, title_rect)
        tempSurface.blit(restart_text, restart_rect)
        tempSurface.blit(quit_text, quit_rect)

        textureData = pygame.image.tostring(tempSurface, "RGBA", True)

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, self.width, self.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, textureData)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glColor3f(1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 1)
        glVertex2f(0, 0)
        glTexCoord2f(1, 1)
        glVertex2f(self.width, 0)
        glTexCoord2f(1, 0)
        glVertex2f(self.width, self.height)
        glTexCoord2f(0, 0)
        glVertex2f(0, self.height)
        glEnd()

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

        glDeleteTextures([texture])
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)

        pygame.display.flip()

        return restart_button_rect, quit_button_rect

    def initOpenGLProjection(self):
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(70, (self.width / self.height), 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)

    def loadTexture(self, filename):
        try:
            import os
            if not os.path.exists(filename):
                print(f"Texture file not found: {filename}")
                return None

            texture_surface = pygame.image.load(filename)
            texture_data = pygame.image.tostring(texture_surface, "RGBA", 1)
            width = texture_surface.get_width()
            height = texture_surface.get_height()

            texture = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, texture_data)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

            print(f"Texture loaded successfully: {filename}")
            return texture
        except Exception as e:
            print(f"Error loading texture: {e}")
            return None

    def createGroundTexture(self):
        """Create a procedural ground texture (grass/dirt)"""
        size = 64
        texture_surface = pygame.Surface((size, size))

        for x in range(size):
            for y in range(size):
                # Create grass-like pattern
                base_green = 60 + random.randint(-10, 10)
                green_variation = 80 + random.randint(-20, 20)
                brown = 40 + random.randint(-10, 10)
                texture_surface.set_at((x, y), (brown, base_green + green_variation, brown))

        texture_data = pygame.image.tostring(texture_surface, "RGB", 0)
        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, size, size, 0, GL_RGB, GL_UNSIGNED_BYTE, texture_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

        print("Ground texture created successfully")
        return texture

    def createBuildingTexture(self):
        """Create a procedural building texture (brick/concrete)"""
        size = 64
        texture_surface = pygame.Surface((size, size))

        for x in range(size):
            for y in range(size):
                # Create brick-like pattern
                brick_row = (y // 8) % 2
                brick_col = ((x + brick_row * 4) // 8)

                if (x % 8 == 0) or (y % 8 == 0):
                    # Mortar lines
                    color = (100 + random.randint(-5, 5), 100 + random.randint(-5, 5), 100 + random.randint(-5, 5))
                else:
                    # Brick color
                    base = 140 + random.randint(-20, 20)
                    color = (base, base - 20, base - 40)

                texture_surface.set_at((x, y), color)

        texture_data = pygame.image.tostring(texture_surface, "RGB", 0)
        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, size, size, 0, GL_RGB, GL_UNSIGNED_BYTE, texture_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

        print("Building texture created successfully")
        return texture

    def initOpenGL(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_LIGHT1)  # Dynamic torch light
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        # Static ambient light
        glLight(GL_LIGHT0, GL_POSITION, (5, 10, 5, 1))
        glLight(GL_LIGHT0, GL_AMBIENT, (0.5, 0.5, 0.6, 1))
        glLight(GL_LIGHT0, GL_DIFFUSE, (1, 0.95, 0.8, 1))

        # Dynamic torch light (will be updated in render)
        glLight(GL_LIGHT1, GL_AMBIENT, (0.3, 0.2, 0.1, 1))
        glLight(GL_LIGHT1, GL_DIFFUSE, (1.0, 0.7, 0.3, 1))
        glLight(GL_LIGHT1, GL_SPECULAR, (1.0, 0.8, 0.4, 1))
        glLight(GL_LIGHT1, GL_CONSTANT_ATTENUATION, 1.0)
        glLight(GL_LIGHT1, GL_LINEAR_ATTENUATION, 0.09)
        glLight(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, 0.032)

        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_EXP)
        glFogfv(GL_FOG_COLOR, (0.53, 0.8, 0.98, 1))
        glFogf(GL_FOG_DENSITY, 0.01)

        self.enemyTexture = self.loadTexture("cactus_texture.png")
        if self.enemyTexture is None:
            self.enemyTexture = self.loadTexture("Diffuse_256x.png")

        # Create procedural textures
        self.groundTexture = self.createGroundTexture()
        self.buildingTexture = self.createBuildingTexture()

        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)

    def drawCube(self, pos, size, color, use_texture=True):
        x, y, z = pos
        w, h, d = size
        r, g, b = color

        glPushMatrix()
        glTranslatef(x, y, z)

        vertices = [
            [-w/2, -h/2, -d/2], [w/2, -h/2, -d/2], [w/2, h/2, -d/2], [-w/2, h/2, -d/2],
            [-w/2, -h/2, d/2], [w/2, -h/2, d/2], [w/2, h/2, d/2], [-w/2, h/2, d/2]
        ]

        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4],
            [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5]
        ]

        texCoords = [
            [0, 0], [1, 0], [1, 1], [0, 1]
        ]

        # Use building texture if available
        if use_texture and self.buildingTexture is not None:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.buildingTexture)
            glColor3f(r, g, b)
        else:
            glColor3f(r, g, b)

        glBegin(GL_QUADS)
        for face in faces:
            for i, vertex in enumerate(face):
                if use_texture and self.buildingTexture is not None:
                    glTexCoord2fv(texCoords[i])
                glVertex3fv(vertices[vertex])
        glEnd()

        if use_texture and self.buildingTexture is not None:
            glDisable(GL_TEXTURE_2D)

        glPopMatrix()

    def drawEnemy(self, enemy):
        if not enemy['alive']:
            return

        x, y, z = enemy['pos']
        w, h, d = enemy['size']
        r, g, b = enemy['color']

        glPushMatrix()
        glTranslatef(x, y, z)

        vertices = [
            [-w/2, -h/2, -d/2], [w/2, -h/2, -d/2], [w/2, h/2, -d/2], [-w/2, h/2, -d/2],
            [-w/2, -h/2, d/2], [w/2, -h/2, d/2], [w/2, h/2, d/2], [-w/2, h/2, d/2]
        ]

        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4],
            [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5]
        ]

        texCoords = [
            [0, 0], [1, 0], [1, 1], [0, 1]
        ]

        if self.enemyTexture is not None:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.enemyTexture)
            glColor3f(1, 1, 1)
        else:
            glColor3f(r, g, b)

        glBegin(GL_QUADS)
        for face in faces:
            for i, vertex in enumerate(face):
                if self.enemyTexture is not None:
                    glTexCoord2fv(texCoords[i])
                glVertex3fv(vertices[vertex])
        glEnd()

        if self.enemyTexture is not None:
            glDisable(GL_TEXTURE_2D)

        glPopMatrix()

        self.drawEnemyHealthBar(enemy)

    def drawEnemyHealthBar(self, enemy):
        x, y, z = enemy['pos']
        h = enemy['size'][1]

        healthPercent = enemy['health'] / enemy['maxHealth']

        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)

        glPushMatrix()
        glTranslatef(x, y + h/2 + 0.5, z)

        glRotatef(-self.yaw, 0, 1, 0)
        glRotatef(self.pitch, 1, 0, 0)

        barWidth = 1.5
        barHeight = 0.15

        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex3f(-barWidth/2, 0, 0)
        glVertex3f(barWidth/2, 0, 0)
        glVertex3f(barWidth/2, barHeight, 0)
        glVertex3f(-barWidth/2, barHeight, 0)
        glEnd()

        healthWidth = barWidth * healthPercent

        if healthPercent > 0.6:
            glColor3f(0, 1, 0)
        elif healthPercent > 0.3:
            glColor3f(1, 1, 0)
        else:
            glColor3f(1, 0, 0)

        glBegin(GL_QUADS)
        glVertex3f(-barWidth/2, 0, 0)
        glVertex3f(-barWidth/2 + healthWidth, 0, 0)
        glVertex3f(-barWidth/2 + healthWidth, barHeight, 0)
        glVertex3f(-barWidth/2, barHeight, 0)
        glEnd()

        glColor3f(1, 1, 1)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex3f(-barWidth/2, 0, 0)
        glVertex3f(barWidth/2, 0, 0)
        glVertex3f(barWidth/2, barHeight, 0)
        glVertex3f(-barWidth/2, barHeight, 0)
        glEnd()

        glPopMatrix()

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

    def drawCrosshair(self):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        glColor3f(0, 1, 0)
        glLineWidth(2)

        cx, cy = self.width // 2, self.height // 2
        size = 10

        glBegin(GL_LINES)
        glVertex2f(cx - size, cy)
        glVertex2f(cx + size, cy)
        glVertex2f(cx, cy - size)
        glVertex2f(cx, cy + size)
        glEnd()

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawHealthBar(self):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        barWidth = 200
        barHeight = 20
        barX = 20
        barY = self.height - 40

        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(barX, barY)
        glVertex2f(barX + barWidth, barY)
        glVertex2f(barX + barWidth, barY + barHeight)
        glVertex2f(barX, barY + barHeight)
        glEnd()

        healthPercent = max(0, self.health / self.maxHealth)
        healthWidth = barWidth * healthPercent

        if healthPercent > 0.6:
            glColor3f(0, 1, 0)
        elif healthPercent > 0.3:
            glColor3f(1, 1, 0)
        else:
            glColor3f(1, 0, 0)

        glBegin(GL_QUADS)
        glVertex2f(barX, barY)
        glVertex2f(barX + healthWidth, barY)
        glVertex2f(barX + healthWidth, barY + barHeight)
        glVertex2f(barX, barY + barHeight)
        glEnd()

        glColor3f(1, 1, 1)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(barX, barY)
        glVertex2f(barX + barWidth, barY)
        glVertex2f(barX + barWidth, barY + barHeight)
        glVertex2f(barX, barY + barHeight)
        glEnd()

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawDamageFlash(self):
        if self.damageFlashTime <= 0:
            return

        alpha = self.damageFlashTime / self.damageFlashDuration

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glColor4f(1, 0, 0, alpha * 0.3)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(self.width, 0)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()

        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawDoorPrompt(self):
        """Show 'Press E to open/close door' when near safe house door"""
        if not self.isPlayerNearDoor():
            return

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        # Draw text background
        textX = self.width // 2 - 100
        textY = self.height // 2 + 100
        textWidth = 200
        textHeight = 30

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(0, 0, 0, 0.6)
        glBegin(GL_QUADS)
        glVertex2f(textX, textY)
        glVertex2f(textX + textWidth, textY)
        glVertex2f(textX + textWidth, textY + textHeight)
        glVertex2f(textX, textY + textHeight)
        glEnd()

        # Draw text outline
        glColor3f(1, 1, 1)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(textX, textY)
        glVertex2f(textX + textWidth, textY)
        glVertex2f(textX + textWidth, textY + textHeight)
        glVertex2f(textX, textY + textHeight)
        glEnd()

        glDisable(GL_BLEND)

        # Render text using pygame
        font = pygame.font.Font(None, 24)
        if self.doorOpen:
            text = font.render("Press E to Close Door", True, (255, 255, 255))
        else:
            text = font.render("Press E to Open Door", True, (255, 255, 255))

        textData = pygame.image.tostring(text, "RGBA", True)

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, text.get_width(), text.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, textData)

        glColor3f(1, 1, 1)
        tw, th = text.get_width(), text.get_height()
        tx = self.width // 2 - tw // 2
        ty = self.height // 2 + 100 + 5

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex2f(tx, ty)
        glTexCoord2f(1, 0)
        glVertex2f(tx + tw, ty)
        glTexCoord2f(1, 1)
        glVertex2f(tx + tw, ty + th)
        glTexCoord2f(0, 1)
        glVertex2f(tx, ty + th)
        glEnd()

        glDeleteTextures([texture])
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawHealthButtonPrompt(self):
        """Show 'Press F to regenerate health' when near the health button"""
        if not self.isPlayerNearHealthButton():
            return

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        # Draw text background
        textX = self.width // 2 - 150
        textY = self.height // 2 + 100
        textWidth = 300
        textHeight = 60

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(0, 0, 0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(textX, textY)
        glVertex2f(textX + textWidth, textY)
        glVertex2f(textX + textWidth, textY + textHeight)
        glVertex2f(textX, textY + textHeight)
        glEnd()

        # Draw text outline
        if self.healthButtonCooldown <= 0:
            glColor3f(0, 1, 0)  # Green when ready
        else:
            glColor3f(1, 0, 0)  # Red when on cooldown
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(textX, textY)
        glVertex2f(textX + textWidth, textY)
        glVertex2f(textX + textWidth, textY + textHeight)
        glVertex2f(textX, textY + textHeight)
        glEnd()

        glDisable(GL_BLEND)

        # Render text using pygame
        font = pygame.font.Font(None, 24)
        if self.healthButtonCooldown <= 0:
            text1 = font.render("Press F to Regenerate Health", True, (0, 255, 0))
            text2 = font.render("Medical Station Ready", True, (255, 255, 255))
        else:
            cooldownLeft = int(self.healthButtonCooldown)
            text1 = font.render("Medical Station on Cooldown", True, (255, 100, 100))
            text2 = font.render(f"Ready in {cooldownLeft} seconds", True, (255, 255, 255))

        # Draw first line
        textData1 = pygame.image.tostring(text1, "RGBA", True)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        texture1 = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture1)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, text1.get_width(), text1.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, textData1)

        glColor3f(1, 1, 1)
        tw1, th1 = text1.get_width(), text1.get_height()
        tx1 = self.width // 2 - tw1 // 2
        ty1 = self.height // 2 + 105

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex2f(tx1, ty1)
        glTexCoord2f(1, 0)
        glVertex2f(tx1 + tw1, ty1)
        glTexCoord2f(1, 1)
        glVertex2f(tx1 + tw1, ty1 + th1)
        glTexCoord2f(0, 1)
        glVertex2f(tx1, ty1 + th1)
        glEnd()

        glDeleteTextures([texture1])

        # Draw second line
        textData2 = pygame.image.tostring(text2, "RGBA", True)
        texture2 = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture2)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, text2.get_width(), text2.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, textData2)

        tw2, th2 = text2.get_width(), text2.get_height()
        tx2 = self.width // 2 - tw2 // 2
        ty2 = self.height // 2 + 130

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex2f(tx2, ty2)
        glTexCoord2f(1, 0)
        glVertex2f(tx2 + tw2, ty2)
        glTexCoord2f(1, 1)
        glVertex2f(tx2 + tw2, ty2 + th2)
        glTexCoord2f(0, 1)
        glVertex2f(tx2, ty2 + th2)
        glEnd()

        glDeleteTextures([texture2])
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawHealthButtonActivationMessage(self):
        """Show 'Health Restored to 100%' message after activating button"""
        if self.healthButtonMessageTime <= 0:
            return

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        # Calculate alpha for fade effect
        alpha = min(1.0, self.healthButtonMessageTime / self.healthButtonMessageDuration)

        # Draw background
        textX = self.width // 2 - 150
        textY = self.height // 2 - 50
        textWidth = 300
        textHeight = 50

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(0, 0.3, 0, alpha * 0.8)
        glBegin(GL_QUADS)
        glVertex2f(textX, textY)
        glVertex2f(textX + textWidth, textY)
        glVertex2f(textX + textWidth, textY + textHeight)
        glVertex2f(textX, textY + textHeight)
        glEnd()

        # Draw outline
        glColor4f(0, 1, 0, alpha)
        glLineWidth(3)
        glBegin(GL_LINE_LOOP)
        glVertex2f(textX, textY)
        glVertex2f(textX + textWidth, textY)
        glVertex2f(textX + textWidth, textY + textHeight)
        glVertex2f(textX, textY + textHeight)
        glEnd()

        # Render text
        font = pygame.font.Font(None, 36)
        text = font.render("Health Restored to 100%!", True, (0, 255, 0))

        textData = pygame.image.tostring(text, "RGBA", True)
        glEnable(GL_TEXTURE_2D)

        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, text.get_width(), text.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, textData)

        glColor4f(1, 1, 1, alpha)
        tw, th = text.get_width(), text.get_height()
        tx = self.width // 2 - tw // 2
        ty = self.height // 2 - 35

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex2f(tx, ty)
        glTexCoord2f(1, 0)
        glVertex2f(tx + tw, ty)
        glTexCoord2f(1, 1)
        glVertex2f(tx + tw, ty + th)
        glTexCoord2f(0, 1)
        glVertex2f(tx, ty + th)
        glEnd()

        glDeleteTextures([texture])
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawWeapon(self):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluPerspective(70, (self.width / self.height), 0.01, 10.0)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        weaponX = 0.3
        weaponY = -0.2 - self.weaponRecoil * 0.05
        weaponZ = -0.5

        glTranslatef(weaponX, weaponY, weaponZ)
        glRotatef(10, 0, 1, 0)
        glRotatef(-5, 1, 0, 0)

        glDisable(GL_FOG)

        glColor3f(0.2, 0.2, 0.2)
        glPushMatrix()
        glScalef(0.05, 0.05, 0.2)
        self.drawSimpleCube()
        glPopMatrix()

        glColor3f(0.3, 0.3, 0.3)
        glPushMatrix()
        glTranslatef(0, 0, -0.1)
        glScalef(0.08, 0.08, 0.05)
        self.drawSimpleCube()
        glPopMatrix()

        glEnable(GL_FOG)

        if self.muzzleFlashTime > 0:
            self.drawMuzzleFlash()

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawSimpleCube(self):
        vertices = [
            [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],
            [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]
        ]
        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4],
            [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5]
        ]
        glBegin(GL_QUADS)
        for face in faces:
            for vertex in face:
                glVertex3fv(vertices[vertex])
        glEnd()

    def drawMuzzleFlash(self):
        alpha = self.muzzleFlashTime / self.muzzleFlashDuration

        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)

        glPushMatrix()
        glTranslatef(0, 0, -0.25)

        size = 0.15 * alpha
        glColor4f(1, 0.9, 0.3, alpha)

        glBegin(GL_TRIANGLES)
        for i in range(8):
            angle1 = (i / 8.0) * 2 * math.pi
            angle2 = ((i + 1) / 8.0) * 2 * math.pi

            glVertex3f(0, 0, 0)
            glVertex3f(math.cos(angle1) * size, math.sin(angle1) * size, 0.1)
            glVertex3f(math.cos(angle2) * size, math.sin(angle2) * size, 0.1)
        glEnd()

        glColor4f(1, 1, 0.5, alpha * 0.5)
        glBegin(GL_QUADS)
        glVertex3f(-size*0.5, -size*0.5, 0)
        glVertex3f(size*0.5, -size*0.5, 0)
        glVertex3f(size*0.5, size*0.5, 0)
        glVertex3f(-size*0.5, size*0.5, 0)
        glEnd()

        glPopMatrix()

        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)

    def drawSafeHouse(self):
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        # Draw walls with texture
        wallColor = [0.6, 0.4, 0.2]

        if self.buildingTexture is not None:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.buildingTexture)
            glColor3f(*wallColor)
        else:
            glColor3f(*wallColor)

        # Back wall
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex3f(x - w/2, y, z - d/2)
        glTexCoord2f(2, 0)
        glVertex3f(x + w/2, y, z - d/2)
        glTexCoord2f(2, 1)
        glVertex3f(x + w/2, y + h, z - d/2)
        glTexCoord2f(0, 1)
        glVertex3f(x - w/2, y + h, z - d/2)
        glEnd()

        # Left wall
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex3f(x - w/2, y, z - d/2)
        glTexCoord2f(2, 0)
        glVertex3f(x - w/2, y, z + d/2)
        glTexCoord2f(2, 1)
        glVertex3f(x - w/2, y + h, z + d/2)
        glTexCoord2f(0, 1)
        glVertex3f(x - w/2, y + h, z - d/2)
        glEnd()

        # Right wall
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex3f(x + w/2, y, z - d/2)
        glTexCoord2f(2, 0)
        glVertex3f(x + w/2, y, z + d/2)
        glTexCoord2f(2, 1)
        glVertex3f(x + w/2, y + h, z + d/2)
        glTexCoord2f(0, 1)
        glVertex3f(x + w/2, y + h, z - d/2)
        glEnd()

        if self.buildingTexture is not None:
            glDisable(GL_TEXTURE_2D)

        # Roof (darker brown)
        glColor3f(0.5, 0.3, 0.1)
        glBegin(GL_QUADS)
        glVertex3f(x - w/2, y + h, z - d/2)
        glVertex3f(x + w/2, y + h, z - d/2)
        glVertex3f(x + w/2, y + h, z + d/2)
        glVertex3f(x - w/2, y + h, z + d/2)
        glEnd()

        # Floor
        glColor3f(0.4, 0.3, 0.15)
        glBegin(GL_QUADS)
        glVertex3f(x - w/2, y, z - d/2)
        glVertex3f(x + w/2, y, z - d/2)
        glVertex3f(x + w/2, y, z + d/2)
        glVertex3f(x - w/2, y, z + d/2)
        glEnd()

        # Front wall with door opening
        doorWidth = 1.5
        doorHeight = 3

        # Left part of front wall
        glColor3f(*wallColor)
        glBegin(GL_QUADS)
        glVertex3f(x - w/2, y, z + d/2)
        glVertex3f(x - doorWidth/2, y, z + d/2)
        glVertex3f(x - doorWidth/2, y + h, z + d/2)
        glVertex3f(x - w/2, y + h, z + d/2)
        glEnd()

        # Right part of front wall
        glBegin(GL_QUADS)
        glVertex3f(x + doorWidth/2, y, z + d/2)
        glVertex3f(x + w/2, y, z + d/2)
        glVertex3f(x + w/2, y + h, z + d/2)
        glVertex3f(x + doorWidth/2, y + h, z + d/2)
        glEnd()

        # Top part of front wall (above door)
        glBegin(GL_QUADS)
        glVertex3f(x - doorWidth/2, y + doorHeight, z + d/2)
        glVertex3f(x + doorWidth/2, y + doorHeight, z + d/2)
        glVertex3f(x + doorWidth/2, y + h, z + d/2)
        glVertex3f(x - doorWidth/2, y + h, z + d/2)
        glEnd()

        # Door (if closed)
        if not self.doorOpen:
            glColor3f(0.3, 0.2, 0.1)
            glBegin(GL_QUADS)
            glVertex3f(x - doorWidth/2, y, z + d/2 + 0.01)
            glVertex3f(x + doorWidth/2, y, z + d/2 + 0.01)
            glVertex3f(x + doorWidth/2, y + doorHeight, z + d/2 + 0.01)
            glVertex3f(x - doorWidth/2, y + doorHeight, z + d/2 + 0.01)
            glEnd()

            # Door handle
            glColor3f(0.8, 0.8, 0.1)
            glPushMatrix()
            glTranslatef(x + doorWidth/2 - 0.3, y + doorHeight/2, z + d/2 + 0.05)
            glScalef(0.15, 0.15, 0.15)
            self.drawSimpleCube()
            glPopMatrix()

        # Health regeneration button on back wall (interior side)
        buttonSize = 0.6
        buttonDepth = 0.15
        buttonX = x
        buttonY = y + 2.5
        buttonZ = z - d/2

        # Button base (panel on wall)
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex3f(buttonX - buttonSize/2, buttonY - buttonSize/2, buttonZ + 0.01)
        glVertex3f(buttonX + buttonSize/2, buttonY - buttonSize/2, buttonZ + 0.01)
        glVertex3f(buttonX + buttonSize/2, buttonY + buttonSize/2, buttonZ + 0.01)
        glVertex3f(buttonX - buttonSize/2, buttonY + buttonSize/2, buttonZ + 0.01)
        glEnd()

        # Button (changes color based on state)
        if self.healthButtonCooldown > 0:
            # Red when on cooldown
            glColor3f(0.5, 0.1, 0.1)
        else:
            # Green when ready
            glColor3f(0.1, 0.8, 0.1)

        # Draw button slightly protruding into the room
        glPushMatrix()
        glTranslatef(buttonX, buttonY, buttonZ + 0.05)
        glScalef(buttonSize * 0.6, buttonSize * 0.6, buttonDepth)
        self.drawSimpleCube()
        glPopMatrix()

        # Add a cross symbol on the button (medical symbol)
        glColor3f(1, 1, 1)
        glLineWidth(3)

        # Horizontal line of cross
        glBegin(GL_LINES)
        glVertex3f(buttonX - 0.15, buttonY, buttonZ + 0.08)
        glVertex3f(buttonX + 0.15, buttonY, buttonZ + 0.08)
        glEnd()

        # Vertical line of cross
        glBegin(GL_LINES)
        glVertex3f(buttonX, buttonY - 0.15, buttonZ + 0.08)
        glVertex3f(buttonX, buttonY + 0.15, buttonZ + 0.08)
        glEnd()

        glLineWidth(1)

    def createParticles(self, pos, count, color, velocity_multiplier=1.0):
        """Create particles at a given position"""
        for i in range(count):
            particle = {
                'pos': list(pos),
                'velocity': [
                    random.uniform(-1, 1) * velocity_multiplier,
                    random.uniform(0.5, 2) * velocity_multiplier,
                    random.uniform(-1, 1) * velocity_multiplier
                ],
                'color': color,
                'lifetime': random.uniform(0.5, 1.5),
                'maxLifetime': random.uniform(0.5, 1.5),
                'size': random.uniform(0.05, 0.15)
            }
            self.particles.append(particle)

    def updateParticles(self, dt):
        """Update all particles"""
        for particle in self.particles[:]:
            particle['lifetime'] -= dt

            if particle['lifetime'] <= 0:
                self.particles.remove(particle)
                continue

            # Update position
            particle['pos'][0] += particle['velocity'][0] * dt
            particle['pos'][1] += particle['velocity'][1] * dt
            particle['pos'][2] += particle['velocity'][2] * dt

            # Apply gravity
            particle['velocity'][1] -= 9.8 * dt

            # Air resistance
            particle['velocity'][0] *= 0.95
            particle['velocity'][2] *= 0.95

    def drawParticles(self):
        """Draw all particles"""
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)

        for particle in self.particles:
            alpha = particle['lifetime'] / particle['maxLifetime']

            glPushMatrix()
            glTranslatef(*particle['pos'])

            # Billboard effect - always face camera
            glRotatef(-self.yaw, 0, 1, 0)
            glRotatef(self.pitch, 1, 0, 0)

            size = particle['size']
            r, g, b = particle['color']
            glColor4f(r, g, b, alpha)

            glBegin(GL_QUADS)
            glVertex3f(-size, -size, 0)
            glVertex3f(size, -size, 0)
            glVertex3f(size, size, 0)
            glVertex3f(-size, size, 0)
            glEnd()

            glPopMatrix()

        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)

    def updateDynamicLight(self):
        """Update dynamic torch light position to follow player"""
        if self.torchLightEnabled:
            # Add flickering effect
            self.torchFlicker += 0.1
            flicker = 0.9 + math.sin(self.torchFlicker * 5) * 0.1

            # Position light slightly in front and above player
            yawRad = math.radians(self.yaw)
            lightX = self.playerPos[0] + math.sin(yawRad) * 0.5
            lightY = self.playerPos[1] + 1.5
            lightZ = self.playerPos[2] - math.cos(yawRad) * 0.5

            glLight(GL_LIGHT1, GL_POSITION, (lightX, lightY, lightZ, 1))
            glLight(GL_LIGHT1, GL_DIFFUSE, (1.0 * flicker, 0.7 * flicker, 0.3 * flicker, 1))

    def drawShadow(self, pos, size):
        """Draw a simple shadow under an object"""
        x, z = pos[0], pos[2]
        shadowSize = max(size[0], size[2]) * 0.8
        shadowY = -0.99  # Just above ground

        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)

        glColor4f(0, 0, 0, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(x - shadowSize/2, shadowY, z - shadowSize/2)
        glVertex3f(x + shadowSize/2, shadowY, z - shadowSize/2)
        glVertex3f(x + shadowSize/2, shadowY, z + shadowSize/2)
        glVertex3f(x - shadowSize/2, shadowY, z + shadowSize/2)
        glEnd()

        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)

    def drawGround(self):
        """Draw textured ground plane"""
        if self.groundTexture is not None:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.groundTexture)
            glColor3f(1, 1, 1)
        else:
            glColor3f(0.35, 0.55, 0.25)

        # Draw large ground plane
        size = 100
        texRepeat = 20

        glBegin(GL_QUADS)
        glNormal3f(0, 1, 0)
        glTexCoord2f(0, 0)
        glVertex3f(-size/2, -1, -size/2)
        glTexCoord2f(texRepeat, 0)
        glVertex3f(size/2, -1, -size/2)
        glTexCoord2f(texRepeat, texRepeat)
        glVertex3f(size/2, -1, size/2)
        glTexCoord2f(0, texRepeat)
        glVertex3f(-size/2, -1, size/2)
        glEnd()

        if self.groundTexture is not None:
            glDisable(GL_TEXTURE_2D)

    def render3D(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glClearColor(0.53, 0.8, 0.98, 1)

        glLoadIdentity()

        # Update dynamic torch light
        self.updateDynamicLight()

        glRotatef(-self.pitch, 1, 0, 0)
        glRotatef(-self.yaw, 0, 1, 0)
        glTranslatef(-self.playerPos[0], -self.playerPos[1], -self.playerPos[2])

        # Draw ground with texture
        self.drawGround()

        self.drawSafeHouse()

        # Draw shadows for cubes
        for cube in self.cubes:
            self.drawShadow(cube['pos'], cube['size'])

        # Draw cubes
        for cube in self.cubes:
            self.drawCube(cube['pos'], cube['size'], cube['color'], use_texture=True)

        # Draw shadows for enemies
        for enemy in self.enemies:
            if enemy['alive']:
                self.drawShadow(enemy['pos'], enemy['size'])

        # Draw enemies
        for enemy in self.enemies:
            if enemy['alive']:
                self.drawEnemy(enemy)

        # Draw particles
        self.drawParticles()

        self.drawWeapon()
        self.drawCrosshair()
        self.drawHealthBar()
        self.drawDamageFlash()
        self.drawDoorPrompt()
        self.drawHealthButtonPrompt()
        self.drawHealthButtonActivationMessage()

        pygame.display.flip()

    def updatePlayer(self, dt):
        if self.isDead:
            return

        if self.damageFlashTime > 0:
            self.damageFlashTime -= dt

        if self.muzzleFlashTime > 0:
            self.muzzleFlashTime -= dt

        if self.weaponRecoil > 0:
            self.weaponRecoil -= self.weaponRecoilRecovery * dt
            if self.weaponRecoil < 0:
                self.weaponRecoil = 0

        if not self.canShoot:
            self.shootTimer += dt
            if self.shootTimer >= self.shootCooldown:
                self.canShoot = True
                self.shootTimer = 0

        if self.doorCooldown > 0:
            self.doorCooldown -= dt

        if self.healthButtonCooldown > 0:
            self.healthButtonCooldown -= dt

        if self.healthButtonMessageTime > 0:
            self.healthButtonMessageTime -= dt

        moveX = 0
        moveZ = 0

        if self.keys['w']:
            moveZ -= 1
        if self.keys['s']:
            moveZ += 1
        if self.keys['a']:
            moveX -= 1
        if self.keys['d']:
            moveX += 1

        if moveX != 0 or moveZ != 0:
            length = math.sqrt(moveX**2 + moveZ**2)
            moveX /= length
            moveZ /= length

        yawRad = math.radians(self.yaw)
        forward = [math.sin(yawRad), 0, math.cos(yawRad)]
        right = [math.cos(yawRad), 0, -math.sin(yawRad)]

        # Calculate new position
        newX = self.playerPos[0] + (forward[0] * moveZ + right[0] * moveX) * self.moveSpeed * dt
        newZ = self.playerPos[2] + (forward[2] * moveZ + right[2] * moveX) * self.moveSpeed * dt

        # Check collision with safe house walls
        if self.canMoveToPosition(newX, newZ, self.playerPos[1]):
            self.playerPos[0] = newX
            self.playerPos[2] = newZ

        self.playerVelocity[1] += self.gravity * dt
        self.playerPos[1] += self.playerVelocity[1] * dt

        groundSize = 50
        onGround = False

        if abs(self.playerPos[0]) <= groundSize and abs(self.playerPos[2]) <= groundSize:
            if self.playerPos[1] <= 2:
                self.playerPos[1] = 2
                self.playerVelocity[1] = 0
                self.isJumping = False
                onGround = True

        for cube in self.cubes:
            cx, cy, cz = cube['pos']
            w, h, d = cube['size']

            cubeTop = cy + h/2

            if (abs(self.playerPos[0] - cx) <= w/2 and
                abs(self.playerPos[2] - cz) <= d/2 and
                self.playerPos[1] <= cubeTop and
                self.playerPos[1] >= cubeTop - 0.5):
                self.playerPos[1] = cubeTop
                self.playerVelocity[1] = 0
                self.isJumping = False
                onGround = True
                break

        if onGround and (moveX != 0 or moveZ != 0) and not self.isJumping:
            self.bobTime += dt * 10
            bobOffset = math.sin(self.bobTime) * 0.15
            self.playerPos[1] += bobOffset

        if self.playerPos[1] < self.voidLevel:
            self.voidDamageTimer += dt
            if self.voidDamageTimer >= self.voidDamageInterval:
                self.health -= 2
                self.voidDamageTimer = 0

                if self.health <= 0:
                    self.respawn()
        else:
            self.voidDamageTimer = 0

        # Update particles
        self.updateParticles(dt)

        self.updateEnemies(dt)

    def updateEnemies(self, dt):
        for enemy in self.enemies:
            if not enemy['alive']:
                continue

            ex, ey, ez = enemy['pos']

            enemy['velocity'] += self.gravity * dt
            enemy['pos'][1] += enemy['velocity'] * dt

            groundSize = 50
            enemyHeight = enemy['size'][1]
            enemyBottom = ey - enemyHeight/2

            if abs(ex) <= groundSize and abs(ez) <= groundSize:
                if enemy['pos'][1] <= enemyHeight/2:
                    enemy['pos'][1] = enemyHeight/2
                    enemy['velocity'] = 0
                    enemy['onGround'] = True

            for cube in self.cubes:
                cx, cy, cz = cube['pos']
                w, h, d = cube['size']

                cubeTop = cy + h/2

                if (abs(ex - cx) <= w/2 and
                    abs(ez - cz) <= d/2 and
                    enemy['pos'][1] - enemyHeight/2 <= cubeTop and
                    enemy['pos'][1] - enemyHeight/2 >= cubeTop - 1.0):
                    enemy['pos'][1] = cubeTop + enemyHeight/2
                    enemy['velocity'] = 0
                    enemy['onGround'] = True
                    break

            toPlayerX = self.playerPos[0] - ex
            toPlayerY = self.playerPos[1] - ey
            toPlayerZ = self.playerPos[2] - ez

            distToPlayer = math.sqrt(toPlayerX**2 + toPlayerZ**2)

            # Check if player is in safe house
            playerInSafeHouse = self.isPlayerInSafeHouse()

            if distToPlayer > 0.5:
                dirX = toPlayerX / distToPlayer
                dirZ = toPlayerZ / distToPlayer

                if distToPlayer > enemy['attackRange']:
                    # Calculate new position
                    newX = enemy['pos'][0] + dirX * enemy['moveSpeed'] * dt
                    newZ = enemy['pos'][2] + dirZ * enemy['moveSpeed'] * dt

                    # Check if enemy can move to new position (check safe house boundary)
                    if self.canEnemyEnterSafeHouse([ex, ez], [newX, enemy['pos'][1], newZ]):
                        enemy['pos'][0] = newX
                        enemy['pos'][2] = newZ

            distToPlayer3D = math.sqrt(toPlayerX**2 + toPlayerY**2 + toPlayerZ**2)

            # Check if player is protected by safe house
            # Player is safe if: in safe house AND (door is closed OR enemy is outside)
            playerProtected = False
            if playerInSafeHouse:
                # Check if enemy is also inside safe house
                enemyInSafeHouse = (abs(ex - self.safeHousePos[0]) < self.safeHouseSize[0]/2 - 0.5 and
                                   abs(ez - self.safeHousePos[2]) < self.safeHouseSize[2]/2 - 0.5)

                # Player is protected if door is closed OR enemy is outside
                if not self.doorOpen or not enemyInSafeHouse:
                    playerProtected = True

            # Only attack if player is not protected
            if distToPlayer3D <= enemy['attackRange'] and not playerProtected:
                if enemy['attackTimer'] <= 0:
                    self.health -= enemy['attackDamage']
                    self.damageFlashTime = self.damageFlashDuration
                    enemy['attackTimer'] = enemy['attackCooldown']

                    # Create red particles when player takes damage
                    self.createParticles(self.playerPos, 5, (1.0, 0.0, 0.0), velocity_multiplier=1.5)

                    print(f"ENEMY ATTACKED! Health: {self.health}/{self.maxHealth}")

                    if self.health <= 0:
                        self.respawn()
                else:
                    enemy['attackTimer'] -= dt
            else:
                if enemy['attackTimer'] > 0:
                    enemy['attackTimer'] -= dt

    def shoot(self):
        if not self.canShoot:
            return

        self.canShoot = False
        self.muzzleFlashTime = self.muzzleFlashDuration
        self.weaponRecoil = 1.0

        # Create muzzle flash particles
        yawRad = math.radians(self.yaw)
        pitchRad = math.radians(self.pitch)
        muzzlePos = [
            self.playerPos[0] + math.sin(yawRad) * 0.5,
            self.playerPos[1] + 0.5,
            self.playerPos[2] - math.cos(yawRad) * 0.5
        ]
        self.createParticles(muzzlePos, 5, (1.0, 0.9, 0.3), velocity_multiplier=0.5)

        dirX = math.sin(yawRad) * math.cos(pitchRad)
        dirY = -math.sin(pitchRad)
        dirZ = math.cos(yawRad) * math.cos(pitchRad)

        shootRange = 10000
        closestEnemy = None
        closestDist = shootRange

        for i, enemy in enumerate(self.enemies):
            if not enemy['alive']:
                continue

            ex, ey, ez = enemy['pos']
            ew, eh, ed = enemy['size']

            toEnemyX = ex - self.playerPos[0]
            toEnemyY = ey - self.playerPos[1]
            toEnemyZ = ez - self.playerPos[2]

            dist = math.sqrt(toEnemyX**2 + toEnemyY**2 + toEnemyZ**2)

            if dist > shootRange or dist < 0.5:
                continue

            toEnemyX /= dist
            toEnemyY /= dist
            toEnemyZ /= dist

            dotProduct = dirX * toEnemyX + dirY * toEnemyY + dirZ * toEnemyZ

            angle = math.acos(max(-1, min(1, dotProduct)))
            angleDegrees = math.degrees(angle)

            hitRadius = max(ew, eh, ed) / dist
            maxAngle = max(15, math.degrees(hitRadius * 5))

            if angleDegrees <= maxAngle:
                if dist < closestDist:
                    closestDist = dist
                    closestEnemy = enemy

        if closestEnemy:
            closestEnemy['health'] -= 25

            # Create blood particles when enemy is hit
            enemyPos = closestEnemy['pos']
            self.createParticles(enemyPos, 8, (0.8, 0.1, 0.1), velocity_multiplier=2.0)

            if closestEnemy['health'] <= 0:
                closestEnemy['alive'] = False
                # Create more particles when enemy dies
                self.createParticles(enemyPos, 15, (0.8, 0.1, 0.1), velocity_multiplier=3.0)

    def canMoveToPosition(self, newX, newZ, newY):
        """Check if player can move to a position (checks safe house wall collisions)"""
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        # Player collision radius (thin to allow close approach)
        playerRadius = 0.3

        # Door parameters
        doorWidth = 1.5
        doorHeight = 3

        # Get old position
        oldX = self.playerPos[0]
        oldZ = self.playerPos[2]

        # Check if at door level
        atDoorLevel = newY < doorHeight

        # Define wall positions
        frontWallZ = z + d/2
        backWallZ = z - d/2
        leftWallX = x - w/2
        rightWallX = x + w/2

        # Check if crossing front wall (with door)
        if (oldZ <= frontWallZ and newZ > frontWallZ) or (oldZ >= frontWallZ and newZ < frontWallZ):
            # Trying to cross front wall
            if abs(newX - x) < w/2:  # Within house X bounds
                # Check if going through door opening
                if abs(newX - x) < doorWidth/2 and atDoorLevel and self.doorOpen:
                    return True  # Can pass through open door
                else:
                    return False  # Blocked by wall or closed door

        # Check if crossing back wall
        if (oldZ >= backWallZ and newZ < backWallZ) or (oldZ <= backWallZ and newZ > backWallZ):
            if abs(newX - x) < w/2:  # Within house X bounds
                return False  # Blocked by back wall

        # Check if crossing left wall
        if (oldX >= leftWallX and newX < leftWallX) or (oldX <= leftWallX and newX > leftWallX):
            if abs(newZ - z) < d/2:  # Within house Z bounds
                return False  # Blocked by left wall

        # Check if crossing right wall
        if (oldX <= rightWallX and newX > rightWallX) or (oldX >= rightWallX and newX < rightWallX):
            if abs(newZ - z) < d/2:  # Within house Z bounds
                return False  # Blocked by right wall

        # No wall crossing detected, allow movement
        return True

    def isPlayerNearDoor(self):
        """Check if player is near the safe house door"""
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        # Door is on the front wall (z + d/2)
        doorZ = z + d/2
        doorX = x

        distX = abs(self.playerPos[0] - doorX)
        distZ = abs(self.playerPos[2] - doorZ)

        # Player is near door if within 3 units
        return distX < 2 and distZ < 3

    def toggleDoor(self):
        """Toggle door open/closed if player is near"""
        if self.isPlayerNearDoor():
            self.doorOpen = not self.doorOpen
            self.doorCooldown = 0.5

    def isPlayerInSafeHouse(self):
        """Check if player is inside the safe house"""
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        return (abs(self.playerPos[0] - x) < w/2 - 0.5 and
                abs(self.playerPos[2] - z) < d/2 - 0.5 and
                self.playerPos[1] < y + h)

    def isPlayerNearHealthButton(self):
        """Check if player is near the health button in the safehouse"""
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        # Button is on back wall (z - d/2)
        buttonX = x
        buttonY = y + 2.5
        buttonZ = z - d/2

        distX = abs(self.playerPos[0] - buttonX)
        distY = abs(self.playerPos[1] - buttonY)
        distZ = abs(self.playerPos[2] - buttonZ)

        # Player is near button if within 2.5 units
        return distX < 1.5 and distY < 2 and distZ < 2.5

    def activateHealthButton(self):
        """Activate the health button to regenerate health"""
        if self.isPlayerNearHealthButton() and self.healthButtonCooldown <= 0:
            self.health = self.maxHealth
            self.healthButtonCooldown = self.healthButtonResetTime
            self.healthButtonMessageTime = self.healthButtonMessageDuration

    def canEnemyEnterSafeHouse(self, oldPos, enemyPos):
        """Check if enemy can move to a position (checks safe house wall collisions)"""
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        oldX, oldZ = oldPos
        newX, newY, newZ = enemyPos

        # Enemy size/collision buffer (larger to prevent clipping through walls)
        enemyBuffer = 1.0

        # Door parameters
        doorWidth = 1.5
        doorHeight = 3

        # Check if at door level
        atDoorLevel = newY < doorHeight

        # Define wall positions with buffer
        frontWallZ = z + d/2
        backWallZ = z - d/2
        leftWallX = x - w/2
        rightWallX = x + w/2

        # Check if enemy is trying to get too close to front wall
        if abs(newZ - frontWallZ) < enemyBuffer:
            # Near front wall
            if abs(newX - x) < w/2 + enemyBuffer:  # Within house X bounds (with buffer)
                # Check if going through door opening
                if abs(newX - x) < doorWidth/2 and atDoorLevel and self.doorOpen:
                    # Only allow if moving through center of door
                    return True
                else:
                    # Too close to wall or closed door - block movement
                    return False

        # Check if enemy is trying to get too close to back wall
        if abs(newZ - backWallZ) < enemyBuffer:
            if abs(newX - x) < w/2 + enemyBuffer:  # Within house X bounds
                return False  # Too close to back wall

        # Check if enemy is trying to get too close to left wall
        if abs(newX - leftWallX) < enemyBuffer:
            if abs(newZ - z) < d/2 + enemyBuffer:  # Within house Z bounds
                return False  # Too close to left wall

        # Check if enemy is trying to get too close to right wall
        if abs(newX - rightWallX) < enemyBuffer:
            if abs(newZ - z) < d/2 + enemyBuffer:  # Within house Z bounds
                return False  # Too close to right wall

        # No wall collision detected, allow movement
        return True

    def respawn(self):
        self.gameOver = True
        self.inGame = False
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)

    def restartGame(self):
        self.health = self.maxHealth
        self.playerPos = self.spawnPoint.copy()
        self.playerVelocity = [0, 0, 0]
        self.isJumping = False
        self.isDead = False
        self.gameOver = False
        self.inGame = True
        self.yaw = 0
        self.pitch = 0

        self.enemies = []
        self.generateEnemies()

        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)

    def isOnGround(self):
        groundSize = 50
        groundY = 0

        if abs(self.playerPos[0]) <= groundSize and abs(self.playerPos[2]) <= groundSize:
            if self.playerPos[1] <= 2:
                return True

        for cube in self.cubes:
            cx, cy, cz = cube['pos']
            w, h, d = cube['size']

            if (abs(self.playerPos[0] - cx) <= w/2 and
                abs(self.playerPos[2] - cz) <= d/2 and
                abs(self.playerPos[1] - (cy + h/2)) <= 0.1):
                return True

        return False

    def handleEvents(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.gameOver:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    restart_rect, quit_rect = self.gameOverRects
                    if restart_rect.collidepoint(event.pos):
                        self.restartGame()
                    elif quit_rect.collidepoint(event.pos):
                        self.running = False
            elif not self.inGame:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    start_rect, quit_rect = self.menuRects
                    if start_rect.collidepoint(event.pos):
                        self.startGame()
                    elif quit_rect.collidepoint(event.pos):
                        self.running = False
            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == K_w:
                        self.keys['w'] = True
                    if event.key == K_a:
                        self.keys['a'] = True
                    if event.key == K_s:
                        self.keys['s'] = True
                    if event.key == K_d:
                        self.keys['d'] = True
                    if event.key == K_SPACE and not self.isJumping:
                        self.playerVelocity[1] = self.jumpStrength
                        self.isJumping = True
                    if event.key == K_e and self.doorCooldown <= 0:
                        self.toggleDoor()
                    if event.key == K_f:
                        self.activateHealthButton()
                    if event.key == K_ESCAPE:
                        self.inGame = False
                        pygame.mouse.set_visible(True)
                        pygame.event.set_grab(False)

                if event.type == pygame.KEYUP:
                    if event.key == K_w:
                        self.keys['w'] = False
                    if event.key == K_a:
                        self.keys['a'] = False
                    if event.key == K_s:
                        self.keys['s'] = False
                    if event.key == K_d:
                        self.keys['d'] = False

                if event.type == pygame.MOUSEMOTION:
                    dx, dy = event.rel
                    self.yaw -= dx * self.mouseSensitivity
                    self.pitch -= dy * self.mouseSensitivity
                    self.pitch = max(-89, min(89, self.pitch))

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.shoot()

    def startGame(self):
        self.inGame = True
        self.initOpenGL()

    def run(self):
        try:
            while self.running:
                dt = self.clock.tick(60) / 1000.0

                self.handleEvents()

                if self.inGame:
                    self.updatePlayer(dt)
                    self.render3D()
                elif self.gameOver:
                    self.gameOverRects = self.showGameOverMenu()
                else:
                    self.menuRects = self.showMenu()

            pygame.quit()
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
            pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()

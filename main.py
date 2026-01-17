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

    def initOpenGL(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        glLight(GL_LIGHT0, GL_POSITION, (5, 10, 5, 1))
        glLight(GL_LIGHT0, GL_AMBIENT, (0.5, 0.5, 0.6, 1))
        glLight(GL_LIGHT0, GL_DIFFUSE, (1, 0.95, 0.8, 1))

        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_EXP)
        glFogfv(GL_FOG_COLOR, (0.53, 0.8, 0.98, 1))
        glFogf(GL_FOG_DENSITY, 0.01)


        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)

    def drawCube(self, pos, size, color):
        x, y, z = pos
        w, h, d = size
        r, g, b = color

        glPushMatrix()
        glTranslatef(x, y, z)
        glColor3f(r, g, b)

        vertices = [
            [-w/2, -h/2, -d/2], [w/2, -h/2, -d/2], [w/2, h/2, -d/2], [-w/2, h/2, -d/2],
            [-w/2, -h/2, d/2], [w/2, -h/2, d/2], [w/2, h/2, d/2], [-w/2, h/2, d/2]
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

        glPopMatrix()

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

    def render3D(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glClearColor(0.53, 0.8, 0.98, 1)

        glLoadIdentity()

        glRotatef(-self.pitch, 1, 0, 0)
        glRotatef(-self.yaw, 0, 1, 0)
        glTranslatef(-self.playerPos[0], -self.playerPos[1], -self.playerPos[2])

        self.drawCube([0, -1, 0], [100, 1, 100], [0.35, 0.55, 0.25])

        for cube in self.cubes:
            self.drawCube(cube['pos'], cube['size'], cube['color'])

        self.drawCrosshair()
        self.drawHealthBar()

        pygame.display.flip()

    def updatePlayer(self, dt):
        if self.isDead:
            return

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

        self.playerPos[0] += (forward[0] * moveZ + right[0] * moveX) * self.moveSpeed * dt
        self.playerPos[2] += (forward[2] * moveZ + right[2] * moveX) * self.moveSpeed * dt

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

    def startGame(self):
        self.inGame = True
        self.initOpenGL()

    def run(self):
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


if __name__ == "__main__":
    game = Game()
    game.run()

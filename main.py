import pygame
from pygame.locals import *
from OpenGL.GL import *
import random

from player import Player
from world import World
from entities import Enemy, Particle
from rendering import Renderer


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

        self.gravity = -20
        self.mouseSensitivity = 0.2

        # Game objects
        self.player = Player()
        self.world = World()
        self.world.generate()

        self.enemies = []
        self.particles = []

        self.renderer = Renderer(self.width, self.height)

        self.menuRects = None
        self.gameOverRects = None

    def generateEnemies(self):
        self.enemies = []
        for i in range(5):
            x = random.uniform(-40, 40)
            z = random.uniform(-40, 40)

            # Don't spawn too close to player
            while (x**2 + z**2)**0.5 < 10:
                x = random.uniform(-40, 40)
                z = random.uniform(-40, 40)

            enemyHeight = 2
            yPos = enemyHeight / 2

            # Check if on a cube
            for cube in self.world.cubes:
                cx, cy, cz = cube['pos']
                w, h, d = cube['size']
                if abs(x - cx) <= w/2 and abs(z - cz) <= d/2:
                    yPos = cy + h/2 + enemyHeight/2
                    break

            self.enemies.append(Enemy([x, yPos, z]))

    def createParticles(self, pos, count, color, velocity_multiplier=1.0):
        for i in range(count):
            self.particles.append(Particle(pos, color, velocity_multiplier))

    def updateGame(self, dt):
        # Update player
        self.player.update(dt, self.gravity, self.world.cubes, self.world.canPlayerMove)

        # Update world
        self.world.update(dt)

        # Update enemies
        playerInSafeHouse = self.world.isPlayerInSafeHouse(self.player.pos)

        for enemy in self.enemies:
            enemy.update(dt, self.player.pos, self.world.cubes, self.gravity, self.world.canEnemyMove)

            # Check if enemy can attack
            enemyInSafeHouse = (abs(enemy.pos[0] - self.world.safeHousePos[0]) < self.world.safeHouseSize[0]/2 - 0.5 and
                               abs(enemy.pos[2] - self.world.safeHousePos[2]) < self.world.safeHouseSize[2]/2 - 0.5)

            playerProtected = playerInSafeHouse and (not self.world.doorOpen or not enemyInSafeHouse)

            if enemy.canAttack(self.player.pos, playerProtected):
                if enemy.attack(dt):
                    isDead = self.player.takeDamage(enemy.attackDamage)
                    self.createParticles(self.player.pos, 5, (1.0, 0.0, 0.0), 1.5)

                    if isDead:
                        self.respawn()

        # Update particles
        self.particles = [p for p in self.particles if p.update(dt, self.gravity)]

        # Check player death
        if self.player.health <= 0:
            self.respawn()

    def handleEvents(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.gameOver:
                if event.type == pygame.MOUSEBUTTONDOWN and self.gameOverRects:
                    restart_rect, quit_rect = self.gameOverRects
                    if restart_rect.collidepoint(event.pos):
                        self.restartGame()
                    elif quit_rect.collidepoint(event.pos):
                        self.running = False

            elif not self.inGame:
                if event.type == pygame.MOUSEBUTTONDOWN and self.menuRects:
                    start_rect, quit_rect = self.menuRects
                    if start_rect.collidepoint(event.pos):
                        self.startGame()
                    elif quit_rect.collidepoint(event.pos):
                        self.running = False

            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == K_w:
                        self.player.keys['w'] = True
                    if event.key == K_a:
                        self.player.keys['a'] = True
                    if event.key == K_s:
                        self.player.keys['s'] = True
                    if event.key == K_d:
                        self.player.keys['d'] = True
                    if event.key == K_SPACE:
                        self.player.jump()
                    if event.key == K_e and self.world.doorCooldown <= 0:
                        self.world.toggleDoor(self.player.pos)
                    if event.key == K_f:
                        if self.world.activateHealthButton(self.player.pos):
                            self.player.restoreHealth()
                    if event.key == K_ESCAPE:
                        self.inGame = False
                        pygame.mouse.set_visible(True)
                        pygame.event.set_grab(False)

                if event.type == pygame.KEYUP:
                    if event.key == K_w:
                        self.player.keys['w'] = False
                    if event.key == K_a:
                        self.player.keys['a'] = False
                    if event.key == K_s:
                        self.player.keys['s'] = False
                    if event.key == K_d:
                        self.player.keys['d'] = False

                if event.type == pygame.MOUSEMOTION:
                    dx, dy = event.rel
                    self.player.yaw -= dx * self.mouseSensitivity
                    self.player.pitch -= dy * self.mouseSensitivity
                    self.player.pitch = max(-89, min(89, self.player.pitch))

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        result = self.player.shoot(self.enemies)
                        if result:
                            enemy, killed = result
                            particleCount = 15 if killed else 8
                            velocityMult = 3.0 if killed else 2.0
                            self.createParticles(enemy.pos, particleCount, (0.8, 0.1, 0.1), velocityMult)

                            # Create muzzle flash particles
                            self.createParticles(self.player.getMuzzlePosition(), 5, (1.0, 0.9, 0.3), 0.5)

    def startGame(self):
        self.inGame = True
        self.renderer.initOpenGL()
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)

    def restartGame(self):
        self.player.reset()
        self.generateEnemies()
        self.particles = []
        self.gameOver = False
        self.inGame = True
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)

    def respawn(self):
        self.gameOver = True
        self.inGame = False
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)

    def run(self):
        try:
            self.generateEnemies()

            while self.running:
                dt = self.clock.tick(60) / 1000.0

                self.handleEvents()

                if self.inGame:
                    self.updateGame(dt)
                    self.renderer.render3D(self.player, self.world, self.enemies, self.particles)
                elif self.gameOver:
                    self.gameOverRects = self.renderer.showGameOverMenu()
                else:
                    self.menuRects = self.renderer.showMenu()

            pygame.quit()
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
            pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()

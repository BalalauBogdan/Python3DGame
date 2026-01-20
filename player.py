import math


class Player:
    def __init__(self):
        self.pos = [0, 2, 0]
        self.velocity = [0, 0, 0]
        self.yaw = 0
        self.pitch = 0
        self.health = 20
        self.maxHealth = 20

        self.moveSpeed = 15
        self.jumpStrength = 10
        self.isJumping = False
        self.bobTime = 0

        self.canShoot = True
        self.shootCooldown = 0.3
        self.shootTimer = 0

        self.weaponRecoil = 0
        self.weaponRecoilRecovery = 10

        self.damageFlashTime = 0
        self.damageFlashDuration = 0.3

        self.muzzleFlashTime = 0
        self.muzzleFlashDuration = 0.1

        self.healthButtonMessageTime = 0
        self.healthButtonMessageDuration = 3

        self.voidLevel = -10
        self.voidDamageTimer = 0
        self.voidDamageInterval = 0.5

        self.keys = {'w': False, 'a': False, 's': False, 'd': False, 'space': False}

    def update(self, dt, gravity, cubes, canMoveCallback):
        # Update timers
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
        if self.healthButtonMessageTime > 0:
            self.healthButtonMessageTime -= dt

        # Calculate movement
        moveX, moveZ = 0, 0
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
        newX = self.pos[0] + (forward[0] * moveZ + right[0] * moveX) * self.moveSpeed * dt
        newZ = self.pos[2] + (forward[2] * moveZ + right[2] * moveX) * self.moveSpeed * dt

        # Check collision and move
        if canMoveCallback(self.pos, [newX, newZ, self.pos[1]]):
            self.pos[0] = newX
            self.pos[2] = newZ

        # Apply gravity
        self.velocity[1] += gravity * dt
        self.pos[1] += self.velocity[1] * dt

        # Ground collision
        onGround = False
        groundSize = 50
        if abs(self.pos[0]) <= groundSize and abs(self.pos[2]) <= groundSize:
            if self.pos[1] <= 2:
                self.pos[1] = 2
                self.velocity[1] = 0
                self.isJumping = False
                onGround = True

        # Cube collision
        for cube in cubes:
            cx, cy, cz = cube['pos']
            w, h, d = cube['size']
            cubeTop = cy + h/2

            if (abs(self.pos[0] - cx) <= w/2 and
                abs(self.pos[2] - cz) <= d/2 and
                self.pos[1] <= cubeTop and
                self.pos[1] >= cubeTop - 0.5):
                self.pos[1] = cubeTop
                self.velocity[1] = 0
                self.isJumping = False
                onGround = True
                break

        # Head bobbing
        if onGround and (moveX != 0 or moveZ != 0) and not self.isJumping:
            self.bobTime += dt * 10
            bobOffset = math.sin(self.bobTime) * 0.15
            self.pos[1] += bobOffset

        # Void damage
        if self.pos[1] < self.voidLevel:
            self.voidDamageTimer += dt
            if self.voidDamageTimer >= self.voidDamageInterval:
                self.health -= 2
                self.voidDamageTimer = 0
        else:
            self.voidDamageTimer = 0

    def jump(self):
        if not self.isJumping:
            self.velocity[1] = self.jumpStrength
            self.isJumping = True

    def shoot(self, enemies):
        if not self.canShoot:
            return None

        self.canShoot = False
        self.muzzleFlashTime = self.muzzleFlashDuration
        self.weaponRecoil = 1.0

        yawRad = math.radians(self.yaw)
        pitchRad = math.radians(self.pitch)

        dirX = math.sin(yawRad) * math.cos(pitchRad)
        dirY = -math.sin(pitchRad)
        dirZ = math.cos(yawRad) * math.cos(pitchRad)

        shootRange = 10000
        closestEnemy = None
        closestDist = shootRange

        for enemy in enemies:
            if not enemy.alive:
                continue

            toEnemyX = enemy.pos[0] - self.pos[0]
            toEnemyY = enemy.pos[1] - self.pos[1]
            toEnemyZ = enemy.pos[2] - self.pos[2]

            dist = math.sqrt(toEnemyX**2 + toEnemyY**2 + toEnemyZ**2)

            if dist > shootRange or dist < 0.5:
                continue

            toEnemyX /= dist
            toEnemyY /= dist
            toEnemyZ /= dist

            dotProduct = dirX * toEnemyX + dirY * toEnemyY + dirZ * toEnemyZ
            angle = math.acos(max(-1, min(1, dotProduct)))
            angleDegrees = math.degrees(angle)

            hitRadius = max(enemy.size) / dist
            maxAngle = max(15, math.degrees(hitRadius * 5))

            if angleDegrees <= maxAngle:
                if dist < closestDist:
                    closestDist = dist
                    closestEnemy = enemy

        if closestEnemy:
            killed = closestEnemy.takeDamage(25)
            return (closestEnemy, killed)

        return None

    def takeDamage(self, damage):
        self.health -= damage
        self.damageFlashTime = self.damageFlashDuration
        return self.health <= 0

    def restoreHealth(self):
        self.health = self.maxHealth
        self.healthButtonMessageTime = self.healthButtonMessageDuration

    def reset(self, spawnPoint=None):
        if spawnPoint is None:
            spawnPoint = [0, 2, 0]
        self.pos = spawnPoint.copy()
        self.velocity = [0, 0, 0]
        self.health = self.maxHealth
        self.isJumping = False
        self.yaw = 0
        self.pitch = 0

    def getMuzzlePosition(self):
        yawRad = math.radians(self.yaw)
        return [
            self.pos[0] + math.sin(yawRad) * 0.5,
            self.pos[1] + 0.5,
            self.pos[2] - math.cos(yawRad) * 0.5
        ]

import pygame
from laser import Laser
from resources import load_image, make_flash
from settings import (SCREEN_WIDTH, ENEMY_TYPES, BOSS_HP, BOSS_SCORE, BOSS_ENRAGE_HP,
                      BOSS_SCALE, BOSS_TOP, BOSS_SPEED, BOSS_SPEED_ENRAGED,
                      BOSS_FIRE_INTERVAL, BOSS_FIRE_INTERVAL_ENRAGED, BOSS_LASER_SPEED,
                      BOSS_FAN_DX, BOSS_PATTERNS, BOSS_LASER_COLOR, DAMAGE_BOSS_LASER)

HIT_FLASH_TIME = 80


class HitFlashMixin:
	"""受擊時短暫閃白的共用邏輯。"""

	def setup_flash(self, image):
		self.base_image = image
		self.flash_image = make_flash(image)
		self.image = image
		self.flash_timer = 0

	def hit(self, damage):
		"""扣血，回傳是否被擊破。"""
		self.hp -= damage
		self.flash_timer = HIT_FLASH_TIME
		return self.hp <= 0

	def update_flash(self, dt):
		if self.flash_timer > 0:
			self.flash_timer -= dt
		self.image = self.flash_image if self.flash_timer > 0 else self.base_image


class Alien(HitFlashMixin, pygame.sprite.Sprite):
	def __init__(self, kind, image_name, x, y):
		super().__init__()
		config = ENEMY_TYPES[kind]
		self.kind = kind
		self.hp = config['hp']
		self.max_hp = config['hp']
		self.value = config['score']
		self.setup_flash(load_image(image_name))
		self.rect = self.image.get_rect(topleft=(x, y))
		self.x, self.y = float(x), float(y)

	def move(self, dx, dy):
		self.x += dx
		self.y += dy
		self.rect.topleft = (round(self.x), round(self.y))

	def update(self, dt):
		self.update_flash(dt)


class Boss(HitFlashMixin, pygame.sprite.Sprite):
	"""敵方母艦：輪替直射與扇形子彈，半血以下加速。"""

	def __init__(self):
		super().__init__()
		self.hp = BOSS_HP
		self.max_hp = BOSS_HP
		self.value = BOSS_SCORE
		self.setup_flash(load_image('extra', BOSS_SCALE))
		self.rect = self.image.get_rect(midtop=(SCREEN_WIDTH / 2, BOSS_TOP))
		self.x = float(self.rect.x)
		self.direction = 1
		self.fire_timer = BOSS_FIRE_INTERVAL
		self.pattern_index = 0

	@property
	def enraged(self):
		return self.hp <= BOSS_ENRAGE_HP

	@property
	def fire_interval(self):
		return BOSS_FIRE_INTERVAL_ENRAGED if self.enraged else BOSS_FIRE_INTERVAL

	def move(self, dt):
		speed = BOSS_SPEED_ENRAGED if self.enraged else BOSS_SPEED
		self.x += self.direction * speed * dt / 1000
		if self.x + self.rect.width >= SCREEN_WIDTH:
			self.x = SCREEN_WIDTH - self.rect.width
			self.direction = -1
		elif self.x <= 0:
			self.x = 0
			self.direction = 1
		self.rect.x = round(self.x)

	def shoot(self):
		pattern = BOSS_PATTERNS[self.pattern_index % len(BOSS_PATTERNS)]
		self.pattern_index += 1
		dxs = BOSS_FAN_DX if pattern == 'fan' else [0]
		return [Laser(self.rect.midbottom, dx, BOSS_LASER_SPEED, DAMAGE_BOSS_LASER,
		              BOSS_LASER_COLOR, (6, 16)) for dx in dxs]

	def update(self, dt):
		"""回傳這一幀新射出的子彈清單。"""
		self.move(dt)
		self.update_flash(dt)
		self.fire_timer -= dt
		if self.fire_timer <= 0:
			self.fire_timer = self.fire_interval
			return self.shoot()
		return []


class Explosion(pygame.sprite.Sprite):
	"""擊破時的擴散光圈。"""
	DURATION = 300

	def __init__(self, center, radius=24, color=(255, 200, 80)):
		super().__init__()
		self.center = center
		self.max_radius = radius
		self.color = color
		self.timer = 0
		self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
		self.rect = self.image.get_rect(center=center)

	def update(self, dt):
		self.timer += dt
		if self.timer >= self.DURATION:
			self.kill()
			return
		progress = self.timer / self.DURATION
		self.image.fill((0, 0, 0, 0))
		radius = max(2, int(self.max_radius * progress))
		alpha = int(255 * (1 - progress))
		pygame.draw.circle(self.image, (*self.color, alpha),
		                   (self.max_radius, self.max_radius), radius, 3)

import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Laser(pygame.sprite.Sprite):
	"""玩家與敵人共用的子彈。dx / dy 是速度（px/s），damage 是命中傷害。"""

	def __init__(self, pos, dx, dy, damage, color='white', size=(4, 20)):
		super().__init__()
		self.image = pygame.Surface(size)
		self.image.fill(color)
		self.rect = self.image.get_rect(center=pos)
		self.x, self.y = float(self.rect.centerx), float(self.rect.centery)
		self.dx = dx
		self.dy = dy
		self.damage = damage

	def update(self, dt):
		seconds = dt / 1000
		self.x += self.dx * seconds
		self.y += self.dy * seconds
		self.rect.center = (round(self.x), round(self.y))
		if (self.rect.bottom < -50 or self.rect.top > SCREEN_HEIGHT + 50
				or self.rect.right < -50 or self.rect.left > SCREEN_WIDTH + 50):
			self.kill()

"""載入圖片與字型的共用工具。"""
import pygame
from settings import asset

_images = {}
_fonts = {}


def load_image(name, scale=1):
	key = (name, scale)
	if key not in _images:
		image = pygame.image.load(asset('graphics', name + '.png')).convert_alpha()
		if scale != 1:
			w, h = image.get_size()
			image = pygame.transform.scale(image, (w * scale, h * scale))
		_images[key] = image
	return _images[key]


def make_flash(image):
	"""回傳同形狀的全白版本，用在受擊閃白。"""
	flash = image.copy()
	flash.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
	return flash


def get_font(size):
	if size not in _fonts:
		_fonts[size] = pygame.font.Font(asset('font', 'Pixeled.ttf'), size)
	return _fonts[size]


def draw_text(surface, text, size, color='white', **pos):
	"""draw_text(screen, 'HI', 10, center=(300, 200))"""
	surf = get_font(size).render(str(text), False, color)
	rect = surf.get_rect(**pos)
	surface.blit(surf, rect)
	return rect

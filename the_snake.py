import sys
from random import choice

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Начальная позиция игрового объекта:
INITIAL_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Все клетки игрового поля:
GRID_POSITIONS = frozenset(
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Направления поворота:
TURNS = {
    pg.K_UP: (UP, DOWN),
    pg.K_DOWN: (DOWN, UP),
    pg.K_LEFT: (LEFT, RIGHT),
    pg.K_RIGHT: (RIGHT, LEFT),
}

# Цвет фона:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки:
BORDER_COLOR = (93, 216, 228)

# Цвет яблока:
APPLE_COLOR = (255, 0, 0)

# Цвет змейки:
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20


# Инициализация Pygame:
pg.init()

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(
        self, body_color=BOARD_BACKGROUND_COLOR, position=INITIAL_POSITION
    ):
        """Инициализирует начальную позицию и цвет объекта."""
        self.position = position
        self.body_color = body_color

    def draw_cell(self, position, color=None, draw_border=True):
        """Отрисовывает одну ячейку игрового поля."""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))

        color = color or self.body_color

        pg.draw.rect(screen, color, rect)

        if draw_border:
            pg.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self):
        """Метод отрисовки игрового объекта."""
        raise NotImplementedError(
            f'Метод draw() не переопределён в классе '
            f'{self.__class__.__name__}.'
        )


class Apple(GameObject):
    """Класс яблока."""

    def __init__(self, occupied_positions=None, body_color=APPLE_COLOR):
        """Инициализирует яблоко и задаёт его случайную позицию."""
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=None):
        """Размещает яблоко в случайной свободной клетке."""
        occupied_positions = occupied_positions or set()

        available_positions = GRID_POSITIONS - set(occupied_positions)

        if available_positions:
            self.position = choice(tuple(available_positions))
        else:
            self.position = None

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        if self.position is not None:
            self.draw_cell(self.position)


class Snake(GameObject):
    """Класс змейки."""

    def __init__(self, body_color=SNAKE_COLOR, position=INITIAL_POSITION):
        """Инициализирует начальное состояние змейки."""
        super().__init__(body_color=body_color, position=position)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку на одну клетку игрового поля."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)

        self.last = None

        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовывает голову змейки и очищает прежнюю клетку хвоста."""
        self.draw_cell(self.get_head_position())

        if self.last is not None:
            self.draw_cell(
                self.last, BOARD_BACKGROUND_COLOR, draw_border=False
            )

    def reset(self):
        """Возвращает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш и закрытие окна игры."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                pg.quit()
                sys.exit()

            if event.key in TURNS:
                new_direction, opposite = TURNS[event.key]

                if game_object.direction != opposite:
                    game_object.next_direction = new_direction


def main():
    """Запускает основной игровой цикл."""
    snake = Snake()
    apple = Apple(snake.positions)

    # Очистка игрового поля:
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        # Ограничение скорости игрового цикла:
        clock.tick(SPEED)

        # Обработка действий пользователя:
        handle_keys(snake)

        # Обновление направления:
        snake.update_direction()

        # Перемещение змейки:
        snake.move()

        # Проверка, съела ли змейка яблоко:
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        # Проверка столкновения змейки с собой:
        elif snake.get_head_position() in snake.positions[4:]:
            snake.reset()

            # Очистка экрана после сброса игры:
            screen.fill(BOARD_BACKGROUND_COLOR)

        # Отрисовка игровых объектов:
        snake.draw()
        apple.draw()

        # Обновление изображения на экране:
        pg.display.update()


if __name__ == '__main__':
    main()

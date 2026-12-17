"""A simple two-player Pong game built with Pygame."""

import random
import sys

import pygame


# Window and gameplay settings
WIDTH, HEIGHT = 900, 600
FPS = 60
PADDLE_WIDTH, PADDLE_HEIGHT = 14, 100
PADDLE_SPEED = 7
BALL_SIZE = 16
BALL_SPEED = 5
WINNING_SCORE = 5

# Colors
BLACK = (12, 14, 22)
WHITE = (240, 242, 248)
MUTED = (135, 145, 165)
ACCENT = (80, 220, 190)


def make_ball(direction=None):
    """Create a centered ball with a randomized launch angle."""
    horizontal = direction if direction is not None else random.choice((-1, 1))
    vertical = random.choice((-1, 1))
    return pygame.Rect(
        WIDTH // 2 - BALL_SIZE // 2,
        HEIGHT // 2 - BALL_SIZE // 2,
        BALL_SIZE,
        BALL_SIZE,
    ), horizontal * BALL_SPEED, vertical * (BALL_SPEED * 0.65)


def reset_match():
    """Return all match state to its starting values."""
    left = pygame.Rect(35, HEIGHT // 2 - PADDLE_HEIGHT // 2,
                       PADDLE_WIDTH, PADDLE_HEIGHT)
    right = pygame.Rect(WIDTH - 35 - PADDLE_WIDTH,
                        HEIGHT // 2 - PADDLE_HEIGHT // 2,
                        PADDLE_WIDTH, PADDLE_HEIGHT)
    ball, vx, vy = make_ball()
    return left, right, ball, vx, vy, 0, 0, False


def draw_center_line(screen):
    for y in range(0, HEIGHT, 28):
        pygame.draw.rect(screen, MUTED, (WIDTH // 2 - 2, y, 4, 15), border_radius=2)


def main():
    pygame.init()
    pygame.display.set_caption("Python Pong")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    title_font = pygame.font.Font(None, 54)
    score_font = pygame.font.Font(None, 76)
    ui_font = pygame.font.Font(None, 27)
    small_font = pygame.font.Font(None, 22)

    left, right, ball, ball_vx, ball_vy, left_score, right_score, game_over = reset_match()
    winner = ""

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if game_over and event.key == pygame.K_r:
                    left, right, ball, ball_vx, ball_vy, left_score, right_score, game_over = reset_match()
                    winner = ""

        keys = pygame.key.get_pressed()

        if not game_over:
            # Paddle movement
            if keys[pygame.K_w]:
                left.y -= PADDLE_SPEED
            if keys[pygame.K_s]:
                left.y += PADDLE_SPEED
            if keys[pygame.K_UP]:
                right.y -= PADDLE_SPEED
            if keys[pygame.K_DOWN]:
                right.y += PADDLE_SPEED

            left.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))
            right.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

            # Ball movement and wall collisions
            ball.x += round(ball_vx)
            ball.y += round(ball_vy)

            if ball.top <= 0 or ball.bottom >= HEIGHT:
                ball_vy *= -1

            # Paddle collisions; adjust the angle based on impact position
            if ball_vx < 0 and ball.colliderect(left) and ball.left >= left.left:
                offset = (ball.centery - left.centery) / (PADDLE_HEIGHT / 2)
                ball_vx = abs(ball_vx) * 1.04
                ball_vy = max(-7, min(7, offset * 5))
                ball.left = left.right
            elif ball_vx > 0 and ball.colliderect(right) and ball.right <= right.right:
                offset = (ball.centery - right.centery) / (PADDLE_HEIGHT / 2)
                ball_vx = -abs(ball_vx) * 1.04
                ball_vy = max(-7, min(7, offset * 5))
                ball.right = right.left

            # Award a point when the ball leaves the screen
            if ball.right < 0:
                right_score += 1
                if right_score >= WINNING_SCORE:
                    game_over, winner = True, "RIGHT PLAYER WINS!"
                else:
                    ball, ball_vx, ball_vy = make_ball(direction=-1)
            elif ball.left > WIDTH:
                left_score += 1
                if left_score >= WINNING_SCORE:
                    game_over, winner = True, "LEFT PLAYER WINS!"
                else:
                    ball, ball_vx, ball_vy = make_ball(direction=1)

        # Draw scene
        screen.fill(BLACK)
        draw_center_line(screen)

        pygame.draw.rect(screen, WHITE, left, border_radius=7)
        pygame.draw.rect(screen, WHITE, right, border_radius=7)
        pygame.draw.ellipse(screen, ACCENT, ball)

        left_text = score_font.render(str(left_score), True, WHITE)
        right_text = score_font.render(str(right_score), True, WHITE)
        screen.blit(left_text, (WIDTH // 2 - 105 - left_text.get_width() // 2, 35))
        screen.blit(right_text, (WIDTH // 2 + 105 - right_text.get_width() // 2, 35))

        title = title_font.render("PONG", True, ACCENT)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT - 45)))

        controls = small_font.render("LEFT: W / S     RIGHT: UP / DOWN", True, MUTED)
        screen.blit(controls, controls.get_rect(center=(WIDTH // 2, HEIGHT - 17)))

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 175))
            screen.blit(overlay, (0, 0))

            win_text = title_font.render(winner, True, ACCENT)
            restart_text = ui_font.render("Press R to play again  |  Esc to quit", True, WHITE)
            screen.blit(win_text, win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 25)))
            screen.blit(restart_text, restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()

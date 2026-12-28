import sys
import pygame

VIRTUAL_WIDTH = 320
VIRTUAL_HEIGHT = 240


def main():
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Test Touch")
    pygame.mouse.set_visible(False)  # Nasconde la freccia del mouse

    win_w, win_h = screen.get_size()
    font = pygame.font.SysFont(None, 20)
    clock = pygame.time.Clock()

    last_pos = None
    last_event = "Tocca lo schermo..."
    is_pressed = False
    press_start = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

            # --- EVENTI MOUSE (usati dalla maggior parte dei touch su X11) ---
            elif event.type == pygame.MOUSEBUTTONDOWN:
                is_pressed = True
                press_start = pygame.time.get_ticks()
                last_pos = event.pos
                last_event = f"MOUSE DOWN {event.pos}"
                print(last_event)

            elif event.type == pygame.MOUSEMOTION and is_pressed:
                last_pos = event.pos
                last_event = f"MOUSE MOVE {event.pos}"

            elif event.type == pygame.MOUSEBUTTONUP:
                duration = pygame.time.get_ticks() - press_start
                is_pressed = False
                last_pos = event.pos
                last_event = f"MOUSE UP {event.pos} ({duration}ms)"
                print(last_event)

            # --- EVENTI TOUCH NATIVI (se esposti dal driver) ---
            elif event.type == pygame.FINGERDOWN:
                px = int(event.x * win_w)
                py = int(event.y * win_h)
                last_pos = (px, py)
                last_event = f"FINGER DOWN id={event.finger_id} ({px},{py})"
                print(last_event)

            elif event.type == pygame.FINGERMOTION:
                px = int(event.x * win_w)
                py = int(event.y * win_h)
                last_pos = (px, py)
                last_event = f"FINGER MOVE id={event.finger_id} ({px},{py})"

            elif event.type == pygame.FINGERUP:
                px = int(event.x * win_w)
                py = int(event.y * win_h)
                last_pos = (px, py)
                last_event = f"FINGER UP id={event.finger_id} ({px},{py})"
                print(last_event)

        screen.fill((24, 28, 36))

        # Disegna un mirino dove il sistema rileva il tocco
        if last_pos:
            color = (0, 255, 120) if is_pressed else (255, 100, 100)
            pygame.draw.circle(screen, color, last_pos, 14, 2)
            pygame.draw.line(
                screen,
                color,
                (last_pos[0] - 20, last_pos[1]),
                (last_pos[0] + 20, last_pos[1]),
                1,
            )
            pygame.draw.line(
                screen,
                color,
                (last_pos[0], last_pos[1] - 20),
                (last_pos[0], last_pos[1] + 20),
                1,
            )

        info_surf = font.render(last_event, True, (255, 255, 255))
        screen.blit(info_surf, (8, 8))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()

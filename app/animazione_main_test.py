import sys
import pygame

# --- CONFIGURAZIONE ---
VIRTUAL_WIDTH = 320
VIRTUAL_HEIGHT = 240
FPS_TARGET = 30
BALL_IMAGE_PATH = (
    "assets/images/ball.png"  # <-- Inserisci qui il percorso della tua immagine
)
BALL_SIZE = (32, 32)  # Dimensione a cui ridimensionare l'immagine (se serve)


def calcola_scaling(win_w, win_h):
    """Calcola dimensioni e offset per centrare il canvas mantenendo le proporzioni."""
    if (win_w, win_h) != (VIRTUAL_WIDTH, VIRTUAL_HEIGHT):
        scale = min(win_w / VIRTUAL_WIDTH, win_h / VIRTUAL_HEIGHT)
        scaled_w = int(VIRTUAL_WIDTH * scale)
        scaled_h = int(VIRTUAL_HEIGHT * scale)
        offset_x = (win_w - scaled_w) // 2
        offset_y = (win_h - scaled_h) // 2
        return scaled_w, scaled_h, offset_x, offset_y, True
    return VIRTUAL_WIDTH, VIRTUAL_HEIGHT, 0, 0, False


def main():
    pygame.init()

    # Avvia direttamente in fullscreen alla risoluzione nativa del monitor
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Liberty - Test Animazione")

    # .convert() ottimizza il trasferimento pixel verso lo schermo
    canvas = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT)).convert()

    # Calcola SUBITO lo scaling per riempire lo schermo sin dal primo frame
    win_w, win_h = screen.get_size()
    scaled_w, scaled_h, offset_x, offset_y, needs_scaling = calcola_scaling(
        win_w, win_h
    )

    # Caricamento immagine della pallina con fallback
    try:
        raw_img = pygame.image.load(BALL_IMAGE_PATH).convert_alpha()
        ball_img = pygame.transform.scale(raw_img, BALL_SIZE)
    except (pygame.error, FileNotFoundError):
        print(
            f"[INFO] Immagine '{BALL_IMAGE_PATH}' non trovata. Uso un cerchio di prova."
        )
        ball_img = pygame.Surface(BALL_SIZE, pygame.SRCALPHA)
        pygame.draw.circle(
            ball_img,
            (255, 100, 100),
            (BALL_SIZE[0] // 2, BALL_SIZE[1] // 2),
            BALL_SIZE[0] // 2,
        )

    ball_rect = ball_img.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2))

    # Posizione in float per movimento fluido con Delta Time (pixel al secondo)
    pos_x = float(ball_rect.x)
    pos_y = float(ball_rect.y)
    vel_x = 110.0  # pixel/secondo in orizzontale
    vel_y = 95.0  # pixel/secondo in verticale

    # Pre-caricamento font per gli FPS
    font = pygame.font.SysFont(None, 20)
    fps_update_timer = 0.0
    fps_surf = font.render("FPS: --", True, (0, 255, 120))

    clock = pygame.time.Clock()
    running = True

    while running:
        # dt = secondi trascorsi dall'ultimo frame (evita scatti se la CPU rallenta)
        dt = clock.tick(FPS_TARGET) / 1000.0

        # 1. Eventi
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                    win_w, win_h = screen.get_size()
                    scaled_w, scaled_h, offset_x, offset_y, needs_scaling = (
                        calcola_scaling(win_w, win_h)
                    )
            elif event.type == pygame.VIDEORESIZE:
                scaled_w, scaled_h, offset_x, offset_y, needs_scaling = calcola_scaling(
                    event.w, event.h
                )

        # 2. Aggiornamento fisica (rimbalzo)
        pos_x += vel_x * dt
        pos_y += vel_y * dt

        if pos_x <= 0:
            pos_x = 0.0
            vel_x = -vel_x
        elif pos_x + ball_rect.width >= VIRTUAL_WIDTH:
            pos_x = float(VIRTUAL_WIDTH - ball_rect.width)
            vel_x = -vel_x

        if pos_y <= 0:
            pos_y = 0.0
            vel_y = -vel_y
        elif pos_y + ball_rect.height >= VIRTUAL_HEIGHT:
            pos_y = float(VIRTUAL_HEIGHT - ball_rect.height)
            vel_y = -vel_y

        ball_rect.x = int(pos_x)
        ball_rect.y = int(pos_y)

        # Aggiorna il testo degli FPS solo ogni 0.5 secondi (risparmia CPU sul Pi Zero!)
        fps_update_timer += dt
        if fps_update_timer >= 0.5:
            fps_update_timer = 0.0
            current_fps = clock.get_fps()
            fps_surf = font.render(f"FPS: {current_fps:.1f}", True, (0, 255, 120))

        # 3. Disegno sul canvas
        canvas.fill((24, 28, 36))
        canvas.blit(ball_img, ball_rect)
        canvas.blit(fps_surf, (6, 6))

        # 4. Output su schermo
        if not needs_scaling:
            screen.blit(canvas, (0, 0))
        else:
            screen.fill((0, 0, 0))
            scaled_canvas = pygame.transform.scale(canvas, (scaled_w, scaled_h))
            screen.blit(scaled_canvas, (offset_x, offset_y))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()

import pygame
import sys
import os

os.environ["SDL_VIDEODRIVER"] = "dummy"

# --- CONFIGURAZIONE ---
APP_NAME = "Liberty"
VIRTUAL_WIDTH = 320
VIRTUAL_HEIGHT = 240
FPS = 30  # 30 FPS dimezzano il carico CPU sul Pi Zero W


def main():
    pygame.mixer.pre_init(frequency=22050, size=-16, channels=1, buffer=512)
    pygame.init()

    # Su Pi Zero W, senza desktop environment (framebuffer/KMS), puoi usare pygame.FULLSCREEN
    # In fase di test su PC, tieni RESIZABLE a 320x240
    screen = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption(APP_NAME)

    # .convert() allinea i bit della superficie allo schermo per velocizzare il blit
    canvas = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT)).convert()

    # 1. PRE-CARICAMENTO RISORSE (fuori dal loop!)
    font = pygame.font.SysFont(None, 28)
    title_surf = font.render("Liberty App", True, (255, 255, 255))
    title_rect = title_surf.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2))

    # Sfondo pre-disegnato (se statico, eviti di ridisegnare rettangoli/forme ogni frame)
    bg_color = (30, 34, 42)
    box_rect = pygame.Rect(60, 80, 200, 80)

    clock = pygame.time.Clock()
    running = True

    # Memorizziamo le dimensioni attuali della finestra per calcolare lo scaling solo quando serve
    last_win_size = screen.get_size()
    scaled_w, scaled_h = VIRTUAL_WIDTH, VIRTUAL_HEIGHT
    offset_x, offset_y = 0, 0
    needs_scaling = False

    # Sound load
    snd_click = load_sound(
        "assets/sounds/mixkit-winning-a-coin-video-game-2069.wav", volume=0.5
    )
    snd_confirm = load_sound(
        "assets/sounds/mixkit-bonus-earned-in-video-game-2058.wav", volume=0.7
    )

    while running:
        # Gestione Eventi
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif event.key in (pygame.K_UP, pygame.K_DOWN):
                    play_sound(snd_click)
                elif event.key == pygame.K_RETURN:
                    play_sound(snd_confirm)

            elif event.type == pygame.VIDEORESIZE:
                # Ricalcoliamo le proporzioni SOLO quando la finestra viene ridimensionata
                win_w, win_h = event.w, event.h
                if (win_w, win_h) != (VIRTUAL_WIDTH, VIRTUAL_HEIGHT):
                    scale = min(win_w / VIRTUAL_WIDTH, win_h / VIRTUAL_HEIGHT)
                    scaled_w = int(VIRTUAL_WIDTH * scale)
                    scaled_h = int(VIRTUAL_HEIGHT * scale)
                    offset_x = (win_w - scaled_w) // 2
                    offset_y = (win_h - scaled_h) // 2
                    needs_scaling = True
                else:
                    needs_scaling = False

        # Disegno sul canvas virtuale
        canvas.fill(bg_color)
        pygame.draw.rect(canvas, (70, 130, 180), box_rect, border_radius=8)
        canvas.blit(title_surf, title_rect)

        # Output su schermo: evita lo scaling se la risoluzione è già 320x240!
        if not needs_scaling:
            screen.blit(canvas, (0, 0))
        else:
            screen.fill((0, 0, 0))
            scaled_canvas = pygame.transform.scale(canvas, (scaled_w, scaled_h))
            screen.blit(scaled_canvas, (offset_x, offset_y))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


def load_sound(path, volume=0.6):
    # loaging a file audio .wav
    try:
        sound = pygame.mixer.Sound(path)
        sound.set_volume(volume)
        return sound
    except (pygame.error, FileNotFoundError):
        return None


def play_sound(sound):
    # Plays the sound only if it is okay
    if sound:
        sound.play()


if __name__ == "__main__":
    main()

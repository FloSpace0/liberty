import os
import platform
import select
import sys
import pygame
from db_main_test import init_db, carica_personaggio, modifica_stat
from config import load_config, save_config, get_active_colors

# Caricamento impostazioni
cfg = load_config()
colors = get_active_colors(cfg)

bg_color = colors["bg"]
box_color = colors["box"]
text_color = colors["text"]
accent_color = colors["accent"]

# Esempio per cambiare tema e salvarlo subito (es. quando premi un tasto nelle impostazioni):
# cfg["theme"] = "pipboy"
# save_config(cfg)
# colors = get_active_colors(cfg)
# --- RILEVAMENTO AUTOMATICO DELL'AMBIENTE ---
# True se siamo su Linux senza server grafico (tipico di SSH sul Raspberry Pi)
IS_HEADLESS = (
    platform.system() == "Linux"
    and not os.environ.get("DISPLAY")
    and not os.environ.get("WAYLAND_DISPLAY")
)

if IS_HEADLESS:
    os.environ["SDL_VIDEODRIVER"] = "dummy"

# --- CONFIGURAZIONE ---
APP_NAME = "Liberty"
VIRTUAL_WIDTH = 320
VIRTUAL_HEIGHT = 240
FPS = 30  # 30 FPS dimezzano il carico CPU sul Pi Zero W01


def load_sound(path, volume=0.01):
    # Caricamento di un file audio .wav in sicurezza
    try:
        sound = pygame.mixer.Sound(path)
        sound.set_volume(volume)
        return sound
    except (pygame.error, FileNotFoundError):
        print(f"[ATTENZIONE] Impossibile caricare il suono: {path}")
        return None


def play_sound(sound):
    # Riproduce il suono solo se è stato caricato correttamente
    if sound:
        sound.play()


def main():
    cfg["theme"] = "pipboy"
    save_config(cfg)
    colors = get_active_colors(cfg)

    pygame.mixer.pre_init(frequency=22050, size=-16, channels=1, buffer=512)
    pygame.init()

    # Caricamento suoni (comune a entrambe le modalità)
    snd_click = load_sound(
        "assets/sounds/mixkit-winning-a-coin-video-game-2069.wav", volume=0.5
    )
    snd_confirm = load_sound(
        "assets/sounds/mixkit-bonus-earned-in-video-game-2058.wav", volume=0.7
    )

    # Inizializzazione risorse grafiche SOLO se non siamo in modalità headless
    screen = None
    canvas = None
    title_surf = None
    title_rect = None
    bg_color = (30, 34, 42)
    box_rect = pygame.Rect(60, 80, 200, 80)
    scaled_w, scaled_h = VIRTUAL_WIDTH, VIRTUAL_HEIGHT
    offset_x, offset_y = 0, 0
    needs_scaling = False

    # Inizializzazione dati utili per DATA BASE DB
    init_db()
    pg = "Error PG not named"
    pg = carica_personaggio("Alex")
    valore_int = str(pg["stat_int"]) if pg else "N/A"

    if not IS_HEADLESS:
        print("[INFO] Modalità GRAFICA attiva (PC / Display).")
        print(
            "Comandi: Freccia Su/Giù = click | Invio = confirm | F11 = fullscreen | ESC = esci"
        )

        # Su Pi Zero W con display, senza desktop environment, puoi usare pygame.FULLSCREEN
        # In fase di test su PC, tieni RESIZABLE a 320x240
        screen = pygame.display.set_mode(
            (VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.RESIZABLE
        )
        pygame.display.set_caption(APP_NAME)

        # .convert() allinea i bit della superficie allo schermo per velocizzare il blit
        canvas = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT)).convert()

        # 1. PRE-CARICAMENTO RISORSE (fuori dal loop!)
        font = pygame.font.SysFont(None, 28)
        title_surf = font.render(str(valore_int), True, (255, 255, 255))
        title_rect = title_surf.get_rect(
            center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2)
        )
    else:
        print("[INFO] Modalità HEADLESS attiva (terminale SSH).")
        print("Comandi: [1]+Invio = click | [2]+Invio = confirm | [q]+Invio = esci")

    clock = pygame.time.Clock()
    running = True

    try:
        while running:
            pg["stat_int"]
            # 1. Gestione Eventi Pygame
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_F11:
                        pygame.display.toggle_fullscreen()
                    elif event.key in (pygame.K_UP, pygame.K_DOWN):
                        print("-> Riproduco click")
                        play_sound(snd_click)
                    elif event.key == pygame.K_RETURN:
                        print("-> Riproduco confirm")
                        play_sound(snd_confirm)
                elif event.type == pygame.VIDEORESIZE and not IS_HEADLESS:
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

            # 2. Gestione Input da Terminale (solo in modalità headless su Linux/Raspberry Pi)
            if IS_HEADLESS and select.select([sys.stdin], [], [], 0)[0]:
                cmd = sys.stdin.readline().strip()
                if cmd == "1":
                    print("-> Riproduco click")
                    play_sound(snd_click)
                elif cmd == "2":
                    print("-> Riproduco confirm")
                    play_sound(snd_confirm)
                elif cmd == "q":
                    running = False

            # 3. Disegno su schermo (solo se NON siamo in modalità headless)
            if not IS_HEADLESS and screen is not None and canvas is not None:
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

    except KeyboardInterrupt:
        pass
    finally:
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main()

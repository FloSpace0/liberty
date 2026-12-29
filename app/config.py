import json
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "settings.json"

# Impostazioni predefinite (usate se settings.json non esiste o manca qualche chiave)
DEFAULT_CONFIG = {
    "theme": "dark",
    "volume_sfx": 0.6,
    "show_fps": False,
    "themes": {
        "dark": {
            "bg": [30, 34, 42],
            "box": [70, 130, 180],
            "text": [255, 255, 255],
            "accent": [0, 255, 120],
        },
        "pipboy": {
            "bg": [10, 20, 10],
            "box": [25, 65, 25],
            "text": [50, 255, 90],
            "accent": [150, 255, 150],
        },
        "amber": {
            "bg": [28, 18, 8],
            "box": [75, 45, 15],
            "text": [255, 176, 0],
            "accent": [255, 215, 80],
        },
    },
}


def load_config():
    """Carica settings.json unendolo ai valori di default."""
    config = DEFAULT_CONFIG.copy()
    config["themes"] = {k: v.copy() for k, v in DEFAULT_CONFIG["themes"].items()}

    if not CONFIG_PATH.exists():
        save_config(config)
        return config

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Aggiorna solo le chiavi presenti nel file
        for key, value in data.items():
            if key == "themes" and isinstance(value, dict):
                config["themes"].update(value)
            else:
                config[key] = value
    except (json.JSONDecodeError, OSError):
        print(
            "[ATTENZIONE] settings.json corrotto o illeggibile, uso i valori di default."
        )

    return config


def save_config(config):
    """Salva le impostazioni in modo sicuro (scrittura atomica)."""
    tmp_path = CONFIG_PATH.with_suffix(".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4)
    tmp_path.replace(CONFIG_PATH)


def get_active_colors(config):
    """Restituisce il dizionario dei colori RGB del tema attivo."""
    theme_name = config.get("theme", "dark")
    themes = config.get("themes", DEFAULT_CONFIG["themes"])
    colors = themes.get(theme_name, DEFAULT_CONFIG["themes"]["dark"])
    # Converte le liste JSON [r, g, b] in tuple (r, g, b) per Pygame
    return {k: tuple(v) for k, v in colors.items()}


if __name__ == "__main__":
    cfg = load_config()
    print(f"Tema attivo: {cfg['theme']}")
    print("Colori attivi:", get_active_colors(cfg))

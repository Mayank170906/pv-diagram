"""Sample 1: Animated OAuth / Login sequence diagram."""

from pathlib import Path

import pv_render  # noqa: F401 - attaches Canvas.render
from pv_diagram import build_sequence

OUT_DIR = Path(__file__).resolve().parent / "output"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    spec = {
        "title": "User Login Flow (Sequence Diagram)",
        "width": 1280,
        "height": 720,
        "background": "#0f172a",
        "fps": 24,
        "duration": 5.0,
        "actors": [
            {"id": "user", "type": "actor", "label": "User"},
            {"id": "web", "type": "module", "label": "Web App"},
            {"id": "auth", "type": "service", "label": "Auth Service"},
            {"id": "db", "type": "db", "label": "Users DB"},
        ],
        "messages": [
            {"from": "user", "to": "web", "label": "Enter credentials", "grow": [0.2, 0.9]},
            {"from": "web", "to": "auth", "label": "POST /login", "grow": [1.0, 1.8]},
            {
                "from": "auth",
                "to": "db",
                "label": "Verify hash",
                "stroke": "#10b981",
                "grow": [1.9, 2.7],
            },
            {
                "from": "db",
                "to": "auth",
                "label": "User record",
                "style": "dotted",
                "stroke": "#facc15",
                "grow": [2.8, 3.4],
            },
            {
                "from": "auth",
                "to": "web",
                "label": "JWT token",
                "style": "dotted",
                "stroke": "#a78bfa",
                "grow": [3.5, 4.2],
            },
            {
                "from": "web",
                "to": "user",
                "label": "Redirect /dashboard",
                "style": "dotted",
                "stroke": "#38bdf8",
                "grow": [4.3, 4.9],
            },
        ],
    }

    canvas, _, _ = build_sequence(spec)
    png = canvas.save_frame(OUT_DIR / "01_login_sequence.png", t=4.95)
    mp4 = canvas.render(OUT_DIR / "01_login_sequence.mp4")
    print(f"Saved {png} and {mp4}")


if __name__ == "__main__":
    main()

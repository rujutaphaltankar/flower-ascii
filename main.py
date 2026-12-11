"""ASCII Flower Studio - run with:  python main.py"""
import animate
import config
import flowers
import garden
import render

NAMES = list(flowers.FLOWERS)


def pick_flower():
    print("\nFlowers:")
    for i, n in enumerate(NAMES, 1):
        print(f"  {i}. {n}")
    choice = input("Choose (number or name): ").strip().lower()
    if choice.isdigit() and 1 <= int(choice) <= len(NAMES):
        return NAMES[int(choice) - 1]
    return choice if choice in NAMES else None


def run_garden():
    seed = None
    while True:
        render.clear_screen()
        c = garden.build_garden(seed)
        print(c.to_text())
        cmd = input("[Enter] new garden | s = save | q = back: ").strip().lower()
        if cmd == "q":
            return
        if cmd == "s":
            path = animate.save_frame("garden", canvas=c)
            input(f"Saved to {path}. Press Enter...")


def settings():
    while True:
        print(f"\nSettings: size {config.WIDTH}x{config.HEIGHT}, scale "
              f"{config.SCALE}, delay {config.FRAME_DELAY}s, color "
              f"{'on' if config.USE_COLOR else 'off'}")
        print("  1. Toggle color   2. Size   3. Speed   4. Back")
        c = input("> ").strip()
        try:
            if c == "1":
                config.USE_COLOR = not config.USE_COLOR
            elif c == "2":
                s = float(input("Flower scale (6-14, default 11): "))
                config.SCALE = s
                config.HEIGHT = int(s * 3.1)
                config.WIDTH = int(s * 6.5)
            elif c == "3":
                config.FRAME_DELAY = float(input("Delay in seconds (0.01-0.2): "))
            elif c == "4":
                return
        except ValueError:
            print("Please enter a number.")


MENU = """
===== ASCII FLOWER STUDIO =====
 1. View a flower
 2. Rotate in 3D        (Ctrl+C to stop)
 3. Bloom animation     (Ctrl+C to stop)
 4. Random garden
 5. Save a flower to .txt
 6. Settings
 q. Quit
"""


def main():
    render.init_terminal()
    while True:
        print(MENU)
        c = input("> ").strip().lower()
        if c == "q":
            break
        elif c in "1235" and c:
            name = pick_flower()
            if not name:
                print("Unknown flower.")
                continue
            if c == "1":
                animate.static(name)
                input("\nPress Enter...")
            elif c == "2":
                animate.rotate(name)
            elif c == "3":
                animate.bloom(name)
            elif c == "5":
                print("Saved to", animate.save_frame(name))
        elif c == "4":
            run_garden()
        elif c == "6":
            settings()


if __name__ == "__main__":
    main()

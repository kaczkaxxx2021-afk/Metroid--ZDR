import math
import random
from settings import TILE
from assets import play_sfx
from world import is_solid_tile


def spawn_particles(state, x, y, color, count=10, speed=240):
    for _ in range(count):
        ang = random.uniform(0, math.tau)
        vel = random.uniform(speed * 0.25, speed)
        state["particles"].append({
            "x": x, "y": y,
            "vx": math.cos(ang) * vel,
            "vy": math.sin(ang) * vel,
            "life": random.uniform(0.16, 0.42),
            "color": color,
            "size": random.randint(2, 4),
        })


def toggle_morph(state):
    """Przełącza Morph Ball z bezpiecznym odsunięciem od ścian."""
    p = state["player"]
    if not p["is_morph"]:
        p["y"] += 20
        p["h"] = 24
        p["w"] = 24
        p["is_morph"] = True
        p["speed_active"] = False
        p["run_time"] = 0.0
        return True

    test_y = p["y"] - 20
    for offset_x in (0.0, -4.0, 4.0):
        cand_x = p["x"] + offset_x
        left_c = int(cand_x // TILE)
        right_c = int((cand_x + 27) // TILE)
        top_r = int(test_y // TILE)
        bot_r = int((test_y + 43) // TILE)
        blocked = any(
            is_solid_tile(state, c, r)
            for r in range(top_r, bot_r + 1)
            for c in range(left_c, right_c + 1)
        )
        if not blocked:
            p["x"] = cand_x
            p["y"] = test_y
            p["h"] = 44
            p["w"] = 28
            p["is_morph"] = False
            return True
    return False


def drop_morph_bomb(state):
    p = state["player"]
    if not p["has_bombs"]:
        state["banner_text"] = "WYMAGANE ULEPSZENIE: MORPH BALL BOMBS (W CATARIS)!"
        state["banner_timer"] = 2.0
        return
    if len(state["bombs"]) >= 3:
        return
    p["fire_cooldown"] = 0.25
    state["bombs"].append({
        "x": p["x"] + p["w"] * 0.5,
        "y": p["y"] + p["h"] * 0.5,
        "timer": 1.05,
    })
    play_sfx(state, "beam")


def fire_weapon(state, mode="BEAM", charged_up=False):
    """Obsługuje 4 osobne tryby strzału z uwzględnieniem Plasma Beam i Super Missile."""
    p = state["player"]
    if p["is_morph"]:
        if mode == "BEAM":
            drop_morph_bomb(state)
        return

    bx = p["x"] + (p["w"] + 6 if p["facing"] == 1 else -12)
    by = p["y"] + p["h"] * 0.42
    is_plasma = p["has_plasma"]

    if mode == "MISSILE":
        if p["missiles"] <= 0:
            state["banner_text"] = "BRAK RAKIET — ZBIERZ AMUNICJĘ LUB ODWIEDŹ STACJĘ ZAPISU!"
            state["banner_timer"] = 1.8
            return
        p["missiles"] -= 1
        p["fire_cooldown"] = 0.24
        is_super = p["has_super"]
        state["bullets"].append({
            "x": bx, "y": by, "vx": p["facing"] * (1080.0 if is_super else 980.0), "vy": 0.0,
            "r": 9 if is_super else 7,
            "dmg": 105 if is_super else 48,
            "kind": "MISSILE",
            "pierce": False,
            "color": (70, 255, 110) if is_super else (255, 95, 50)
        })
        play_sfx(state, "missile")
        spawn_particles(state, bx, by, (70, 255, 110) if is_super else (255, 130, 50), 8, 180)
        return

    if mode == "UP SHOT":
        ux = p["x"] + p["w"] * 0.5
        uy = p["y"] - 8
        if p["omega_zone"] > 0:
            p["fire_cooldown"] = 0.22
            state["bullets"].append({
                "x": ux, "y": uy, "vx": 0.0, "vy": -1150.0,
                "r": 14, "dmg": 125, "kind": "OMEGA_BLAST", "pierce": False, "color": (255, 200, 45)
            })
            play_sfx(state, "charge")
        elif charged_up and p["has_charge"]:
            p["fire_cooldown"] = 0.28
            state["bullets"].append({
                "x": ux, "y": uy, "vx": 0.0, "vy": -1020.0,
                "r": 14, "dmg": 68 if is_plasma else 44, "kind": "CHARGE", "pierce": is_plasma,
                "color": (70, 255, 130) if is_plasma else (0, 240, 255)
            })
            play_sfx(state, "charge")
            spawn_particles(state, ux, uy, (0, 240, 255), 12, 220)
        else:
            p["fire_cooldown"] = 0.14
            state["bullets"].append({
                "x": ux, "y": uy, "vx": 0.0, "vy": -1080.0,
                "r": 6 if is_plasma else 5, "dmg": 26 if is_plasma else 15,
                "kind": "PLASMA" if is_plasma else "BEAM", "pierce": is_plasma,
                "color": (70, 255, 130) if is_plasma else (120, 255, 220)
            })
            play_sfx(state, "plasma" if is_plasma else "beam")
        return

    if mode == "CHARGE":
        if p["omega_zone"] > 0:
            p["fire_cooldown"] = 0.30
            state["bullets"].append({
                "x": bx, "y": by, "vx": p["facing"] * 1140.0, "vy": 0.0,
                "r": 16, "dmg": 135, "kind": "OMEGA_BLAST", "pierce": False, "color": (255, 200, 45)
            })
            state["shake"] = 0.2
            play_sfx(state, "charge")
            spawn_particles(state, bx, by, (255, 210, 60), 20, 340)
            return
        if not p["has_charge"]:
            state["banner_text"] = "WYMAGANE ULEPSZENIE: CHARGE BEAM (WSCHODNIA ARTARIA)!"
            state["banner_timer"] = 2.0
            return
        p["fire_cooldown"] = 0.28
        state["bullets"].append({
            "x": bx, "y": by, "vx": p["facing"] * 1020.0, "vy": 0.0,
            "r": 14, "dmg": 72 if is_plasma else 44, "kind": "CHARGE", "pierce": is_plasma,
            "color": (70, 255, 130) if is_plasma else (0, 240, 255)
        })
        play_sfx(state, "charge")
        spawn_particles(state, bx, by, (70, 255, 130) if is_plasma else (0, 240, 255), 14, 260)
        return

    if p["omega_zone"] > 0:
        state["bullets"].append({
            "x": bx, "y": by + random.uniform(-3, 3), "vx": p["facing"] * 1240.0, "vy": 0.0,
            "r": 5, "dmg": 18, "kind": "OMEGA_STREAM", "pierce": False, "color": (255, 225, 90)
        })
        p["fire_cooldown"] = 0.075
        play_sfx(state, "beam")
    else:
        state["bullets"].append({
            "x": bx, "y": by, "vx": p["facing"] * (1140.0 if is_plasma else 1060.0), "vy": 0.0,
            "r": 6 if is_plasma else 5, "dmg": 26 if is_plasma else 15,
            "kind": "PLASMA" if is_plasma else "BEAM", "pierce": is_plasma,
            "color": (70, 255, 130) if is_plasma else (120, 255, 220)
        })
        p["fire_cooldown"] = 0.14
        play_sfx(state, "plasma" if is_plasma else "beam")

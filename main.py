import math
import os
import random
import sys
import traceback
import pygame

from settings import WIDTH, HEIGHT, TARGET_FPS, TILE, MAP_COLS, MAP_ROWS
from assets import build_pixel_assets, build_synth_sounds, play_sfx
from world import (
    build_world,
    get_minimap_color,
    is_solid_tile,
    touching_magnet_wall,
    move_entity_grid,
)
from combat import spawn_particles, toggle_morph, fire_weapon
from renderer import draw_game

CRASH_LOG_PATH = "/sdcard/Download/metroid_crash.txt"


def _write_crash_log(exc_text: str) -> None:
    try:
        os.makedirs(os.path.dirname(CRASH_LOG_PATH), exist_ok=True)
        with open(CRASH_LOG_PATH, "w", encoding="utf-8") as f:
            f.write(exc_text)
    except Exception:
        try:
            with open("metroid_crash.txt", "w", encoding="utf-8") as f:
                f.write(exc_text)
        except Exception:
            pass


def get_touch_buttons():
    return {
        "LEFT": pygame.Rect(18, 575, 102, 100),
        "RIGHT": pygame.Rect(130, 575, 102, 100),
        "MORPH": pygame.Rect(18, 462, 102, 98),
        "CLOAK": pygame.Rect(130, 462, 102, 98),
        "BEAM": pygame.Rect(862, 575, 110, 100),
        "MISSILE": pygame.Rect(982, 575, 110, 100),
        "CHARGE": pygame.Rect(862, 462, 110, 98),
        "UP SHOT": pygame.Rect(982, 462, 110, 98),
        "JUMP": pygame.Rect(1106, 575, 152, 100),
        "DASH": pygame.Rect(1106, 462, 152, 98),
        "MELEE": pygame.Rect(1106, 352, 152, 95),
        "MAP": pygame.Rect(1080, 44, 175, 108),
    }


def create_new_game(assets, sounds):
    grid, doors, h_doors, pickups, save_stations = build_world()
    explored = [[False for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]

    minimap_surf = pygame.Surface((MAP_COLS, MAP_ROWS)).convert()
    minimap_surf.fill((4, 8, 16))

    enemies = [
        {"type": "muzby", "x": 31 * TILE, "y": 36 * TILE + 4, "vx": 85, "min_x": 26 * TILE, "max_x": 34 * TILE, "hp": 30, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "muzby", "x": 42 * TILE, "y": 34 * TILE + 4, "vx": -95, "min_x": 38 * TILE, "max_x": 46 * TILE, "hp": 30, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "autsharp", "x": 16 * TILE, "y": 23 * TILE + 4, "vx": 110, "min_x": 14 * TILE, "max_x": 19 * TILE, "hp": 40, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "muzby", "x": 91 * TILE, "y": 33 * TILE + 4, "vx": 90, "min_x": 88 * TILE, "max_x": 95 * TILE, "hp": 35, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "autsharp", "x": 105 * TILE, "y": 30 * TILE + 4, "vx": -120, "min_x": 100 * TILE, "max_x": 113 * TILE, "hp": 45, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "autsharp", "x": 62 * TILE, "y": 45 * TILE + 4, "vx": 130, "min_x": 55 * TILE, "max_x": 63 * TILE, "hp": 50, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "pyro_bug", "x": 130 * TILE, "y": 45 * TILE + 4, "vx": 135, "min_x": 124 * TILE, "max_x": 144 * TILE, "hp": 55, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "pyro_bug", "x": 156 * TILE, "y": 46 * TILE + 4, "vx": -145, "min_x": 151 * TILE, "max_x": 160 * TILE, "hp": 55, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "pyro_bug", "x": 168 * TILE, "y": 37 * TILE + 4, "vx": 150, "min_x": 166 * TILE, "max_x": 174 * TILE, "hp": 60, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 0.0},
        {"type": "drone", "x": 195 * TILE, "y": 50 * TILE, "vx": 165, "min_x": 186 * TILE, "max_x": 225 * TILE, "hp": 70, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 1.6},
        {"type": "turret", "x": 215 * TILE, "y": 52 * TILE + 4, "vx": 0, "min_x": 215 * TILE, "max_x": 215 * TILE, "hp": 80, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 1.4},
        {"type": "drone", "x": 236 * TILE, "y": 31 * TILE, "vx": 130, "min_x": 233 * TILE, "max_x": 240 * TILE, "hp": 75, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 1.5},
        {"type": "turret", "x": 222 * TILE, "y": 38 * TILE + 4, "vx": 0, "min_x": 222 * TILE, "max_x": 222 * TILE, "hp": 85, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 1.3},
        {"type": "drone", "x": 210 * TILE, "y": 11 * TILE, "vx": -180, "min_x": 190 * TILE, "max_x": 228 * TILE, "hp": 85, "alive": True, "windup": 0.0, "stun": 0.0, "shoot_cd": 1.35},
    ]

    return {
        "assets": assets,
        "sounds": sounds,
        "status": "PLAYING",
        "grid": grid,
        "explored": explored,
        "minimap_surf": minimap_surf,
        "doors": doors,
        "h_doors": h_doors,
        "pickups": pickups,
        "save_stations": save_stations,
        "active_save_id": 0,
        "buttons": get_touch_buttons(),
        "banner_text": "ARTARIA -> CATARIS -> ITORASH: ZDOBYWAJ MOCE CHOZO I POKONAJ RAVEN BEAKA!",
        "banner_timer": 4.8,
        "checkpoint": {"x": 5.0 * TILE, "y": 36.0 * TILE, "hp": 99, "missiles": 0},
        "player": {
            "x": 6.0 * TILE,
            "y": 36.0 * TILE,
            "w": 28,
            "h": 44,
            "vx": 0.0,
            "vy": 0.0,
            "facing": 1,
            "on_ground": False,
            "on_magnet": False,
            "magnet_detach": 0.0,
            "jumps_left": 2,
            "is_morph": False,
            "cloaked": False,
            "hp": 99,
            "max_hp": 99,
            "missiles": 0,
            "max_missiles": 0,
            "aeion": 100.0,
            "has_flash": False,
            "has_charge": False,
            "has_varia": False,
            "has_bombs": False,
            "has_magnet": False,
            "has_cloak": False,
            "has_speed": False,
            "has_plasma": False,
            "has_super": False,
            "has_screw": False,
            "run_time": 0.0,
            "speed_active": False,
            "screw_active": False,
            "omega_zone": 0,
            "dash_timer": 0.0,
            "dash_cooldown": 0.0,
            "melee_timer": 0.0,
            "melee_cd": 0.0,
            "fire_cooldown": 0.0,
            "invuln_timer": 0.0,
            "anim_timer": 0.0,
            "ghosts": [],
        },
        "emmis": [
            {
                "id": 1, "name": "E.M.M.I.-01P", "skin": "white",
                "x": 64.0 * TILE, "y": 36.0 * TILE, "w": 32, "h": 60,
                "vx": 0.0, "vy": 0.0, "facing": -1, "on_ground": False,
                "state": "PATROL", "target_x": 58.0 * TILE, "state_timer": 0.0,
                "armor": 80.0, "speed_mult": 0.85,
                "min_col": 53, "max_col": 81, "min_row": 25, "max_row": 37, "alive": True,
            },
            {
                "id": 2, "name": "E.M.M.I.-02SM", "skin": "white",
                "x": 84.0 * TILE, "y": 19.0 * TILE, "w": 32, "h": 60,
                "vx": 0.0, "vy": 0.0, "facing": -1, "on_ground": False,
                "state": "PATROL", "target_x": 62.0 * TILE, "state_timer": 0.0,
                "armor": 120.0, "speed_mult": 1.12,
                "min_col": 44, "max_col": 112, "min_row": 6, "max_row": 20, "alive": True,
            },
            {
                "id": 3, "name": "E.M.M.I.-03MB", "skin": "green",
                "x": 142.0 * TILE, "y": 19.0 * TILE, "w": 32, "h": 60,
                "vx": 0.0, "vy": 0.0, "facing": -1, "on_ground": False,
                "state": "PATROL", "target_x": 126.0 * TILE, "state_timer": 0.0,
                "armor": 150.0, "speed_mult": 1.28,
                "min_col": 119, "max_col": 162, "min_row": 6, "max_row": 20, "alive": True,
            },
            {
                "id": 4, "name": "E.M.M.I.-04SB", "skin": "yellow",
                "x": 205.0 * TILE, "y": 37.0 * TILE, "w": 32, "h": 60,
                "vx": 0.0, "vy": 0.0, "facing": -1, "on_ground": False,
                "state": "PATROL", "target_x": 190.0 * TILE, "state_timer": 0.0,
                "armor": 185.0, "speed_mult": 1.42,
                "min_col": 181, "max_col": 231, "min_row": 25, "max_row": 38, "alive": True,
            },
        ],
        "central_units": [
            {"id": 1, "x": 78.5 * TILE, "y": 26.2 * TILE, "r": 22, "hp": 90.0, "max_hp": 90.0, "shoot_timer": 1.5, "alive": True},
            {"id": 2, "x": 47.5 * TILE, "y": 8.2 * TILE, "r": 24, "hp": 140.0, "max_hp": 140.0, "shoot_timer": 1.3, "alive": True},
            {"id": 3, "x": 123.5 * TILE, "y": 8.2 * TILE, "r": 24, "hp": 170.0, "max_hp": 170.0, "shoot_timer": 1.15, "alive": True},
            {"id": 4, "x": 183.5 * TILE, "y": 26.5 * TILE, "r": 24, "hp": 210.0, "max_hp": 210.0, "shoot_timer": 1.05, "alive": True},
        ],
        "bosses": [
            {
                "id": "corpius", "name": "CORPIUS PROTOTYPE",
                "x": 106.0 * TILE, "y": 43.2 * TILE, "w": 84, "h": 84,
                "vx": -140.0, "facing": -1, "min_x": 99 * TILE, "max_x": 111 * TILE,
                "hp": 260.0, "max_hp": 260.0, "shoot_timer": 1.4, "alive": True,
            },
            {
                "id": "kraid", "name": "KRAID — WŁADCA REAKTORA",
                "x": 152.0 * TILE, "y": 49.0 * TILE, "w": 128, "h": 128,
                "vx": -95.0, "facing": -1, "min_x": 149 * TILE, "max_x": 163 * TILE,
                "hp": 420.0, "max_hp": 420.0, "shoot_timer": 1.15, "alive": True,
            },
            {
                "id": "chozo_soldier", "name": "ELITARNY CHOZO SOLDIER",
                "x": 214.0 * TILE, "y": 36.8 * TILE, "w": 66, "h": 66,
                "vx": -190.0, "facing": -1, "min_x": 204 * TILE, "max_x": 227 * TILE,
                "hp": 320.0, "max_hp": 320.0, "shoot_timer": 1.05, "alive": True,
            },
            {
                "id": "raven_beak", "name": "RAVEN BEAK — WŁADCA PLEMIENIA MAWKIN",
                "x": 195.0 * TILE, "y": 18.0 * TILE, "w": 104, "h": 96,
                "vx": -220.0, "facing": -1, "min_x": 184 * TILE, "max_x": 227 * TILE,
                "hp": 680.0, "max_hp": 680.0, "shoot_timer": 0.95, "alive": True,
            },
        ],
        "enemies": enemies,
        "bullets": [],
        "bombs": [],
        "enemy_bullets": [],
        "drops": [],
        "particles": [],
        "counter_window": 0.0,
        "counter_emmi_id": 0,
        "shake": 0.0,
        "cam_x": 0.0,
        "cam_y": 700.0,
        "time": 0.0,
        "kills": 0,
        "parries": 0,
    }


def update_game(state, dt, controls, triggers):
    p = state["player"]

    if state["banner_timer"] > 0:
        state["banner_timer"] = max(0.0, state["banner_timer"] - dt)

    pc = int((p["x"] + p["w"] / 2) // TILE)
    pr = int((p["y"] + p["h"] / 2) // TILE)
    mm = state["minimap_surf"]
    for rr in range(max(0, pr - 6), min(MAP_ROWS, pr + 7)):
        for cc in range(max(0, pc - 9), min(MAP_COLS, pc + 10)):
            if not state["explored"][rr][cc]:
                state["explored"][rr][cc] = True
                mm.set_at((cc, rr), get_minimap_color(state["grid"][rr][cc]))

    if p["invuln_timer"] > 0:
        p["invuln_timer"] = max(0.0, p["invuln_timer"] - dt)
    if p["fire_cooldown"] > 0:
        p["fire_cooldown"] = max(0.0, p["fire_cooldown"] - dt)
    if p["dash_cooldown"] > 0:
        p["dash_cooldown"] = max(0.0, p["dash_cooldown"] - dt)
    if p["melee_cd"] > 0:
        p["melee_cd"] = max(0.0, p["melee_cd"] - dt)
    if p["melee_timer"] > 0:
        p["melee_timer"] = max(0.0, p["melee_timer"] - dt)
    if p["magnet_detach"] > 0:
        p["magnet_detach"] = max(0.0, p["magnet_detach"] - dt)

    if triggers["CLOAK"]:
        if not p["has_cloak"]:
            state["banner_text"] = "WYMAGANE ULEPSZENIE: PHANTOM CLOAK (W CATARIS)!"
            state["banner_timer"] = 2.0
        elif not p["cloaked"] and p["aeion"] >= 15.0:
            p["cloaked"] = True
        else:
            p["cloaked"] = False

    if p["cloaked"]:
        drain = 11.0 if (abs(p["vx"]) < 10 and p["on_ground"]) else 24.0
        p["aeion"] -= drain * dt
        if p["aeion"] <= 0.0:
            p["aeion"] = 0.0
            p["cloaked"] = False
    elif p["dash_timer"] <= 0 and p["aeion"] < 100.0:
        p["aeion"] = min(100.0, p["aeion"] + 25.0 * dt)

    if triggers["MORPH"] and not p["on_magnet"]:
        toggle_morph(state)

    if triggers["MELEE"] and p["melee_cd"] <= 0 and not p["is_morph"]:
        p["melee_timer"] = 0.22
        p["melee_cd"] = 0.55
        if p["on_ground"]:
            p["vx"] = p["facing"] * 340.0
        play_sfx(state, "parry")

    if triggers["DASH"]:
        if not p["has_flash"]:
            state["banner_text"] = "WYMAGANE ULEPSZENIE: FLASH SHIFT (ŚWIĄTYNIA CHOZO W ARTARII)!"
            state["banner_timer"] = 2.0
        elif p["dash_cooldown"] <= 0 and p["aeion"] >= 30.0:
            p["aeion"] -= 30.0
            p["dash_timer"] = 0.16
            p["dash_cooldown"] = 0.26
            p["magnet_detach"] = 0.2
            spawn_particles(state, p["x"] + p["w"] / 2, p["y"] + p["h"] / 2, (0, 240, 255), 12, 230)

    move_dir = (1 if controls["RIGHT"] else 0) - (1 if controls["LEFT"] else 0)
    if move_dir != 0:
        if move_dir != p["facing"]:
            p["run_time"] = 0.0
            p["speed_active"] = False
        p["facing"] = move_dir
        p["anim_timer"] += dt * (15.0 if p["speed_active"] else 10.0)
    else:
        p["anim_timer"] = 0.0
        p["run_time"] = 0.0
        p["speed_active"] = False

    if p["has_speed"] and not p["is_morph"] and move_dir != 0 and (p["on_ground"] or p["speed_active"]):
        p["run_time"] += dt
        if p["run_time"] >= 1.05 and not p["speed_active"]:
            p["speed_active"] = True
            play_sfx(state, "boost")
            spawn_particles(state, p["x"] + p["w"] / 2, p["y"] + p["h"] / 2, (0, 210, 255), 18, 280)
    elif not p["on_ground"] and not p["speed_active"]:
        p["run_time"] = 0.0

    p["on_magnet"] = (
        p["has_magnet"]
        and not p["is_morph"]
        and p["magnet_detach"] <= 0.0
        and touching_magnet_wall(state, p)
    )

    if p["dash_timer"] > 0:
        p["dash_timer"] -= dt
        p["vx"] = p["facing"] * 860.0
        p["vy"] = 0.0
        p["ghosts"].append({"x": p["x"], "y": p["y"], "life": 0.16})
    else:
        max_spd = 580.0 if p["speed_active"] else (385.0 if p["is_morph"] else 340.0)
        accel = 3200.0 if p["speed_active"] else (2650.0 if p["on_ground"] else 1900.0)
        if move_dir != 0:
            p["vx"] += move_dir * accel * dt
            p["vx"] = max(-max_spd, min(max_spd, p["vx"]))
        else:
            fric = 2400.0 if p["on_ground"] else 950.0
            if abs(p["vx"]) <= fric * dt:
                p["vx"] = 0.0
            else:
                p["vx"] -= math.copysign(fric * dt, p["vx"])

        if p["speed_active"]:
            p["ghosts"].append({"x": p["x"], "y": p["y"], "life": 0.11})

        if p["on_ground"] or p["on_magnet"]:
            p["jumps_left"] = 2
            p["screw_active"] = False
        elif p["jumps_left"] == 2:
            p["jumps_left"] = 1

        if p["on_magnet"]:
            if controls["MORPH"]:
                p["vy"] = 245.0
            elif move_dir != 0:
                p["vy"] = -245.0
            elif not p["on_ground"]:
                p["vy"] = 0.0

            if triggers["JUMP"]:
                p["vy"] = -580.0
                if not p["on_ground"]:
                    p["vx"] = -p["facing"] * 380.0
                    p["facing"] *= -1
                p["jumps_left"] = 1
                p["on_ground"] = False
                p["on_magnet"] = False
                p["magnet_detach"] = 0.22
                play_sfx(state, "jump")
        else:
            if triggers["JUMP"] and p["jumps_left"] > 0:
                can_jump = True
                if p["is_morph"]:
                    can_jump = toggle_morph(state)
                if can_jump:
                    is_first_jump = (p["jumps_left"] == 2)
                    p["vy"] = -580.0 if is_first_jump else -560.0
                    p["jumps_left"] -= 1
                    p["on_ground"] = False
                    p["magnet_detach"] = 0.18
                    if not is_first_jump and p["has_screw"]:
                        p["screw_active"] = True
                        play_sfx(state, "screw")
                    else:
                        play_sfx(state, "jump" if is_first_jump else "double_jump")
                    spawn_particles(
                        state,
                        p["x"] + p["w"] / 2,
                        p["y"] + p["h"],
                        (70, 255, 130) if p["screw_active"] else ((0, 235, 255) if is_first_jump else (255, 215, 70)),
                        16 if p["screw_active"] else (8 if is_first_jump else 14),
                        240 if p["screw_active"] else (150 if is_first_jump else 210),
                    )

            p["vy"] = min(900.0, p["vy"] + 1480.0 * dt)

    if p["speed_active"]:
        ahead_c = int((p["x"] + (p["w"] + 4 if p["facing"] == 1 else -4)) // TILE)
        top_r = max(0, int(p["y"] // TILE))
        bot_r = min(MAP_ROWS - 1, int((p["y"] + p["h"] - 1) // TILE))
        if 0 <= ahead_c < MAP_COLS:
            for rr in range(top_r, bot_r + 1):
                if state["grid"][rr][ahead_c] == "B":
                    state["grid"][rr][ahead_c] = "."
                    mm.set_at((ahead_c, rr), get_minimap_color("."))
                    state["shake"] = 0.22
                    play_sfx(state, "bomb")
                    spawn_particles(state, ahead_c * TILE + 16, rr * TILE + 16, (0, 210, 255), 18, 280)

    blocked_x = move_entity_grid(state, p, p["vx"] * dt, p["vy"] * dt)
    if blocked_x:
        p["run_time"] = 0.0
        p["speed_active"] = False

    for g in p["ghosts"][:]:
        g["life"] -= dt
        if g["life"] <= 0:
            p["ghosts"].remove(g)

    if state["counter_window"] > 0 and (triggers["BEAM"] or triggers["MELEE"]):
        if p["is_morph"]:
            toggle_morph(state)
        for em in state["emmis"]:
            if em["id"] == state["counter_emmi_id"] and em["alive"]:
                em["state"] = "STUNNED"
                em["state_timer"] = 2.9
                em["vx"] = p["facing"] * 360.0
                em["vy"] = -250.0
                p["invuln_timer"] = 1.1
                state["parries"] += 1
                state["shake"] = 0.24
                play_sfx(state, "parry")
                spawn_particles(state, em["x"] + 16, em["y"] + 28, (255, 200, 45), 25, 360)
        state["counter_window"] = 0.0
        return

    if p["fire_cooldown"] <= 0:
        if triggers["MISSILE"]:
            fire_weapon(state, "MISSILE")
        elif triggers["CHARGE"] and controls["UP SHOT"]:
            fire_weapon(state, "UP SHOT", charged_up=True)
        elif triggers["CHARGE"]:
            fire_weapon(state, "CHARGE")
        elif controls["UP SHOT"]:
            fire_weapon(state, "UP SHOT", charged_up=False)
        elif controls["BEAM"]:
            fire_weapon(state, "BEAM")

    p_rect = pygame.Rect(int(p["x"]), int(p["y"]), p["w"], p["h"])
    for bm in state["bombs"][:]:
        bm["timer"] -= dt
        if bm["timer"] <= 0:
            bx, by = bm["x"], bm["y"]
            play_sfx(state, "bomb")
            state["shake"] = 0.16
            spawn_particles(state, bx, by, (255, 190, 45), 24, 300)

            if p["is_morph"] and math.hypot((p["x"] + 12) - bx, (p["y"] + 12) - by) < 52:
                p["vy"] = -520.0
                p["on_ground"] = False

            c0 = max(0, int((bx - 48) // TILE))
            c1 = min(MAP_COLS - 1, int((bx + 48) // TILE))
            r0 = max(0, int((by - 48) // TILE))
            r1 = min(MAP_ROWS - 1, int((by + 48) // TILE))
            for rr in range(r0, r1 + 1):
                for cc in range(c0, c1 + 1):
                    if state["grid"][rr][cc] == "X":
                        state["grid"][rr][cc] = "."
                        mm.set_at((cc, rr), get_minimap_color("."))
                        spawn_particles(state, cc * TILE + 16, rr * TILE + 16, (255, 145, 35), 14, 240)

            for en in state["enemies"]:
                if en["alive"] and math.hypot(en["x"] + 14 - bx, en["y"] + 14 - by) < 68:
                    en["hp"] -= 55
                    if en["hp"] <= 0:
                        en["alive"] = False
                        state["kills"] += 1

            for bs in state["bosses"]:
                if bs["alive"] and math.hypot(bs["x"] + bs["w"] * 0.5 - bx, bs["y"] + bs["h"] * 0.5 - by) < 95:
                    bs["hp"] -= 50
                    if bs["hp"] <= 0:
                        bs["alive"] = False
                        state["kills"] += 1
                        state["shake"] = 0.55
                        play_sfx(state, "bomb")
                        state["banner_text"] = f"{bs['name']} POKONANY!"
                        state["banner_timer"] = 5.0
                        spawn_particles(state, bs["x"] + bs["w"] * 0.5, bs["y"] + bs["h"] * 0.5, (255, 210, 60), 65, 500)

            state["bombs"].remove(bm)

    foot_r = min(MAP_ROWS - 1, int((p["y"] + p["h"] - 2) // TILE))
    foot_c1 = max(0, min(MAP_COLS - 1, int((p["x"] + 3) // TILE)))
    foot_c2 = max(0, min(MAP_COLS - 1, int((p["x"] + p["w"] - 4) // TILE)))
    in_lava = state["grid"][foot_r][foot_c1] == "V" or state["grid"][foot_r][foot_c2] == "V"
    if in_lava and not p["has_varia"] and p["invuln_timer"] <= 0:
        p["hp"] = max(0, p["hp"] - 25)
        p["vy"] = -450.0
        p["invuln_timer"] = 0.9
        play_sfx(state, "hit")
        state["banner_text"] = "UWAGA: EKSTREMALNA TEMPERATURA! ZDOBĄDŹ VARIA SUIT W GÓRNEJ ARTARII!"
        state["banner_timer"] = 3.0
        if p["hp"] <= 0:
            state["status"] = "GAMEOVER"

    for sv in state["save_stations"]:
        sx, sy = sv["col"] * TILE, sv["row"] * TILE
        if abs(p["x"] - sx) < 36 and abs(p["y"] + p["h"] - (sy + TILE)) < 24:
            need_heal = p["hp"] < p["max_hp"] or p["missiles"] < p["max_missiles"]
            new_station = state["active_save_id"] != sv["id"]
            if need_heal or new_station:
                p["hp"] = p["max_hp"]
                p["missiles"] = p["max_missiles"]
                state["active_save_id"] = sv["id"]
                state["checkpoint"] = {"x": float(sx), "y": float(sy - 16), "hp": p["max_hp"], "missiles": p["max_missiles"]}
                state["banner_text"] = "POSTĘP ZAPISANY — PUNKT KONTROLNY AKTYWNY"
                state["banner_timer"] = 2.4
                play_sfx(state, "pickup")
                spawn_particles(state, sx + 16, sy, (0, 255, 170), 16, 200)

    for pk in state["pickups"]:
        if pk["taken"]:
            continue
        pk_rect = pygame.Rect(pk["col"] * TILE, pk["row"] * TILE, TILE, TILE)
        if p_rect.colliderect(pk_rect):
            pk["taken"] = True
            play_sfx(state, "pickup")
            spawn_particles(state, pk_rect.centerx, pk_rect.centery, (255, 215, 55), 24, 280)
            state["banner_text"] = pk["label"]
            state["banner_timer"] = 3.8

            if pk["type"] == "MAP":
                for r in range(MAP_ROWS):
                    for c in range(MAP_COLS):
                        if not state["explored"][r][c]:
                            state["explored"][r][c] = True
                            mm.set_at((c, r), get_minimap_color(state["grid"][r][c]))
            elif pk["type"] == "ETANK":
                p["max_hp"] += 100
                p["hp"] = p["max_hp"]
            elif pk["type"] == "MISSILE_MAIN":
                p["max_missiles"] += 15
                p["missiles"] = p["max_missiles"]
            elif pk["type"] == "MTANK":
                bonus = 15 if pk["id"] in ("MTANK_4", "MTANK_5") else (10 if pk["id"] == "MTANK_3" else 5)
                p["max_missiles"] += bonus
                p["missiles"] = min(p["max_missiles"], p["missiles"] + bonus)
            elif pk["type"] == "FLASH":
                p["has_flash"] = True
            elif pk["type"] == "CHARGE":
                p["has_charge"] = True
            elif pk["type"] == "VARIA":
                p["has_varia"] = True
            elif pk["type"] == "BOMBS":
                p["has_bombs"] = True
            elif pk["type"] == "MAGNET":
                p["has_magnet"] = True
            elif pk["type"] == "CLOAK":
                p["has_cloak"] = True
            elif pk["type"] == "SPEED":
                p["has_speed"] = True
            elif pk["type"] == "PLASMA":
                p["has_plasma"] = True
            elif pk["type"] == "SUPER":
                p["has_super"] = True
            elif pk["type"] == "SCREW":
                p["has_screw"] = True
            elif pk["type"] == "GATE":
                corpius = state["bosses"][0]
                if corpius["alive"]:
                    pk["taken"] = False
                    state["banner_text"] = "POKONAJ STRAŻNIKA CORPIUS PROTOTYPE, ABY WEJŚĆ DO CATARIS!"
                    state["banner_timer"] = 2.5
                else:
                    p["x"] = 121.0 * TILE
                    p["y"] = 45.0 * TILE
            elif pk["type"] == "ITORASH_GATE":
                kraid = state["bosses"][1]
                if kraid["alive"]:
                    pk["taken"] = False
                    state["banner_text"] = "POKONAJ KRAIDA, ABY OTWORZYĆ PRZEJŚCIE DO ITORASH!"
                    state["banner_timer"] = 2.5
            elif pk["type"] == "VICTORY":
                raven = state["bosses"][3]
                if not raven["alive"]:
                    state["status"] = "VICTORY"
                else:
                    pk["taken"] = False
                    state["banner_text"] = "POKONAJ RAVEN BEAKA, ABY UKOŃCZYĆ GRĘ!"
                    state["banner_timer"] = 2.5

    for d in state["doors"]:
        if d["open"] and d["timer"] > 0:
            d["timer"] -= dt
            if d["timer"] <= 0:
                d["open"] = False

    for em in state["emmis"]:
        if not em["alive"]:
            continue

        if em["state"] == "STUNNED":
            em["state_timer"] -= dt
            em["vy"] = min(900.0, em["vy"] + 1480.0 * dt)
            move_entity_grid(state, em, em["vx"] * dt, em["vy"] * dt)
            em["vx"] *= 0.92
            em["x"] = max(float((em["min_col"] + 1) * TILE), min(float((em["max_col"] - 1) * TILE), em["x"]))
            if em["state_timer"] <= 0:
                em["state"] = "CHASE"
            continue

        in_zone = (em["min_col"] * TILE <= p["x"] <= em["max_col"] * TILE) and (em["min_row"] * TILE <= p["y"] <= em["max_row"] * TILE)
        dx = (p["x"] + p["w"] / 2) - (em["x"] + em["w"] / 2)
        dy = (p["y"] + p["h"] / 2) - (em["y"] + em["h"] / 2)
        dist = math.hypot(dx, dy)

        detected = (
            in_zone
            and not p["cloaked"]
            and dist < 350
            and (dx * em["facing"] > -30)
            and abs(dy) < 140
            and p["dash_timer"] <= 0
        )
        if detected:
            em["state"] = "CHASE"
            em["state_timer"] = 4.5

        if em["state"] == "PATROL":
            spd = 165.0 * em["speed_mult"]
            if abs(em["x"] - em["target_x"]) < 24:
                em["target_x"] = random.uniform((em["min_col"] + 2) * TILE, (em["max_col"] - 2) * TILE)
            em["facing"] = 1 if em["target_x"] > em["x"] else -1
            em["vx"] = em["facing"] * spd
        elif em["state"] == "CHASE":
            spd = 310.0 * em["speed_mult"]
            em["state_timer"] -= dt
            if not p["cloaked"]:
                em["facing"] = 1 if dx >= 0 else -1
            em["vx"] = em["facing"] * spd
            if em["state_timer"] <= 0 and (not in_zone or dist > 480 or p["cloaked"]):
                em["state"] = "PATROL"

        if em["x"] < (em["min_col"] + 1) * TILE:
            em["x"] = float((em["min_col"] + 1) * TILE)
            em["facing"] = 1
        elif em["x"] > (em["max_col"] - 1) * TILE:
            em["x"] = float((em["max_col"] - 1) * TILE)
            em["facing"] = -1

        em["vy"] = min(900.0, em["vy"] + 1480.0 * dt)
        blocked = move_entity_grid(state, em, em["vx"] * dt, em["vy"] * dt)
        if em["on_ground"] and (blocked or (em["state"] == "CHASE" and dy < -50 and abs(dx) < 250)):
            em["vy"] = -600.0
            em["on_ground"] = False

        e_rect = pygame.Rect(int(em["x"]), int(em["y"]), em["w"], em["h"])
        if p_rect.colliderect(e_rect) and p["invuln_timer"] <= 0 and state["counter_window"] <= 0:
            state["counter_window"] = 0.36
            state["counter_emmi_id"] = em["id"]

    for cu in state["central_units"]:
        if not cu["alive"]:
            continue
        if math.hypot(p["x"] - cu["x"], p["y"] - cu["y"]) < 520:
            cu["shoot_timer"] -= dt
            if cu["shoot_timer"] <= 0:
                cu["shoot_timer"] = 1.65
                ang = math.atan2((p["y"] + 18) - cu["y"], (p["x"] + 14) - cu["x"])
                state["enemy_bullets"].append({
                    "x": cu["x"], "y": cu["y"],
                    "vx": math.cos(ang) * 330.0, "vy": math.sin(ang) * 330.0, "r": 7
                })

    melee_rect = pygame.Rect(
        int(p["x"] + (p["w"] if p["facing"] == 1 else -34)),
        int(p["y"] - 4),
        34,
        p["h"] + 8,
    )
    for en in state["enemies"]:
        if not en["alive"]:
            continue
        if en["stun"] > 0:
            en["stun"] -= dt
            continue

        if en["vx"] != 0:
            en["x"] += en["vx"] * dt
            if en["x"] <= en["min_x"]:
                en["x"] = float(en["min_x"])
                en["vx"] = abs(en["vx"])
            elif en["x"] >= en["max_x"]:
                en["x"] = float(en["max_x"])
                en["vx"] = -abs(en["vx"])

        if en["type"] in ("drone", "turret") and math.hypot(p["x"] - en["x"], p["y"] - en["y"]) < 460:
            en["shoot_cd"] -= dt
            if en["shoot_cd"] <= 0:
                en["shoot_cd"] = 1.65
                ang = math.atan2((p["y"] + 18) - (en["y"] + 14), (p["x"] + 14) - (en["x"] + 14))
                state["enemy_bullets"].append({
                    "x": en["x"] + 14, "y": en["y"] + 14,
                    "vx": math.cos(ang) * 340.0, "vy": math.sin(ang) * 340.0, "r": 6
                })

        dist_p = abs((p["x"] + 14) - (en["x"] + 14))
        if dist_p < 140 and abs(p["y"] - en["y"]) < 48:
            en["windup"] = min(1.0, en["windup"] + dt)
        else:
            en["windup"] = 0.0

        en_rect = pygame.Rect(int(en["x"]), int(en["y"]), 28, 28)

        if (p["speed_active"] or p["screw_active"]) and p_rect.colliderect(en_rect):
            en["alive"] = False
            state["kills"] += 1
            state["shake"] = 0.14
            play_sfx(state, "bomb")
            spawn_particles(state, en["x"] + 14, en["y"] + 14, (0, 235, 255), 18, 280)
            state["drops"].append({"x": en["x"] + 14, "y": en["y"] + 14, "kind": "HP", "life": 12.0})
            continue

        if p["melee_timer"] > 0 and melee_rect.colliderect(en_rect):
            en["stun"] = 2.6
            en["hp"] -= 25
            state["parries"] += 1
            play_sfx(state, "parry")
            spawn_particles(state, en["x"] + 14, en["y"] + 14, (70, 255, 120), 16, 260)
            if en["hp"] <= 0:
                en["alive"] = False
                state["kills"] += 1
                state["drops"].append({"x": en["x"] + 14, "y": en["y"] + 14, "kind": "HP", "life": 12.0})
                state["drops"].append({"x": en["x"] + 18, "y": en["y"] + 10, "kind": "MISSILE", "life": 12.0})
            continue

        if p_rect.colliderect(en_rect) and p["invuln_timer"] <= 0 and p["dash_timer"] <= 0:
            p["hp"] = max(0, p["hp"] - 14)
            p["invuln_timer"] = 0.75
            p["vx"] = -p["facing"] * 260.0
            p["vy"] = -240.0
            state["shake"] = 0.14
            play_sfx(state, "hit")
            if p["hp"] <= 0:
                state["status"] = "GAMEOVER"

    for bs in state["bosses"]:
        if not bs["alive"]:
            continue
        if math.hypot(p["x"] - bs["x"], p["y"] - bs["y"]) < 760:
            rage = 1.35 if bs["hp"] < bs["max_hp"] * 0.5 else 1.0
            bs["x"] += bs["vx"] * rage * dt
            if bs["x"] < bs["min_x"]:
                bs["x"] = float(bs["min_x"])
                bs["vx"] = abs(bs["vx"])
                bs["facing"] = 1
            elif bs["x"] > bs["max_x"]:
                bs["x"] = float(bs["max_x"])
                bs["vx"] = -abs(bs["vx"])
                bs["facing"] = -1

            bs["shoot_timer"] -= dt * rage
            if bs["shoot_timer"] <= 0:
                if bs["id"] == "raven_beak":
                    bs["shoot_timer"] = 1.05
                    spreads = (-0.34, -0.17, 0.0, 0.17, 0.34)
                elif bs["id"] == "kraid":
                    bs["shoot_timer"] = 1.25
                    spreads = (-0.26, -0.13, 0.0, 0.13, 0.26)
                elif bs["id"] == "chozo_soldier":
                    bs["shoot_timer"] = 1.15
                    spreads = (-0.12, 0.12)
                else:
                    bs["shoot_timer"] = 1.4
                    spreads = (-0.18, 0.0, 0.18)

                cx = bs["x"] + bs["w"] * 0.5
                cy = bs["y"] + bs["h"] * 0.42
                spd = 430.0 if bs["id"] == "raven_beak" else 380.0
                for sp in spreads:
                    ang = math.atan2((p["y"] + 20) - cy, (p["x"] + 14) - cx) + sp
                    state["enemy_bullets"].append({
                        "x": cx, "y": cy,
                        "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd, "r": 8
                    })

            b_rect = pygame.Rect(int(bs["x"]), int(bs["y"]), bs["w"], bs["h"])
            if p_rect.colliderect(b_rect) and p["invuln_timer"] <= 0 and p["dash_timer"] <= 0:
                if p["screw_active"]:
                    bs["hp"] -= 35
                    p["vy"] = -420.0
                    p["invuln_timer"] = 0.45
                    play_sfx(state, "parry")
                    spawn_particles(state, p["x"] + 14, p["y"] + 20, (70, 255, 130), 16, 260)
                    if bs["hp"] <= 0:
                        bs["alive"] = False
                        state["kills"] += 1
                        state["shake"] = 0.55
                        play_sfx(state, "bomb")
                        state["banner_text"] = f"{bs['name']} POKONANY!"
                        state["banner_timer"] = 5.0
                else:
                    p["hp"] = max(0, p["hp"] - 24)
                    p["invuln_timer"] = 0.85
                    p["vx"] = -p["facing"] * 320.0
                    p["vy"] = -280.0
                    state["shake"] = 0.2
                    play_sfx(state, "hit")
                    if p["hp"] <= 0:
                        state["status"] = "GAMEOVER"

    for b in state["bullets"][:]:
        b["x"] += b["vx"] * dt
        b["y"] += b.get("vy", 0.0) * dt
        bc = int(b["x"] // TILE)
        br = int(b["y"] // TILE)

        hit_door = False
        for d in state["doors"]:
            if not d["open"] and d["col"] == bc and d["row"] <= br <= d["row"] + 2:
                hit_door = True
                if d["type"] == "BLUE":
                    d["open"] = True
                    d["timer"] = 4.0
                elif d["type"] == "MISSILE" and b["kind"] == "MISSILE":
                    d["open"] = True
                    d["timer"] = 0.0
                    state["banner_text"] = "ŚLUZA RAKIETOWA ODBLOKOWANA!"
                    state["banner_timer"] = 2.0
                elif d["type"] == "PLASMA" and (b["kind"] == "PLASMA" or b.get("pierce")):
                    d["open"] = True
                    d["timer"] = 0.0
                    state["banner_text"] = "WROTA PLAZMOWE ITORASH OTWARTE!"
                    state["banner_timer"] = 2.2
                elif d["type"] == "EMMI":
                    d["open"] = True
                    d["timer"] = 3.5

        for hd in state["h_doors"]:
            if not hd["open"] and hd["row"] == br and hd["col"] <= bc < hd["col"] + hd["w"]:
                hit_door = True
                if hd["type"] == "CHARGE" and b["kind"] in ("CHARGE", "OMEGA_BLAST"):
                    hd["open"] = True
                    state["banner_text"] = "BRAMA CHARGE BEAM OTWARTA!"
                    state["banner_timer"] = 2.5

        if hit_door or is_solid_tile(state, bc, br):
            spawn_particles(state, b["x"], b["y"], b["color"], 6, 150)
            state["bullets"].remove(b)
            continue

        b_rect = pygame.Rect(int(b["x"] - b["r"]), int(b["y"] - b["r"]), b["r"] * 2, b["r"] * 2)
        consumed = False

        for cu in state["central_units"]:
            if cu["alive"] and math.hypot(b["x"] - cu["x"], b["y"] - cu["y"]) <= cu["r"] + b["r"]:
                cu["hp"] -= b["dmg"]
                spawn_particles(state, b["x"], b["y"], (255, 200, 45), 10, 220)
                consumed = True
                if cu["hp"] <= 0:
                    cu["alive"] = False
                    p["omega_zone"] = cu["id"]
                    state["shake"] = 0.35
                    play_sfx(state, "pickup")
                    state["banner_text"] = f"CENTRAL UNIT 0{cu['id']} ZNISZCZONY — OMEGA CANNON AKTYWNY!"
                    state["banner_timer"] = 4.0
                    spawn_particles(state, cu["x"], cu["y"], (255, 210, 50), 42, 420)
                break

        if not consumed:
            for em in state["emmis"]:
                if not em["alive"]:
                    continue
                e_rect = pygame.Rect(int(em["x"]), int(em["y"]), em["w"], em["h"])
                if b_rect.colliderect(e_rect):
                    consumed = True
                    if b["kind"] in ("OMEGA_STREAM", "OMEGA_BLAST") and p["omega_zone"] == em["id"]:
                        if em["armor"] > 0:
                            em["armor"] = max(0.0, em["armor"] - b["dmg"])
                            if b["vx"] != 0:
                                em["vx"] = math.copysign(160.0, b["vx"])
                            spawn_particles(state, b["x"], b["y"], (255, 210, 50), 10, 240)
                        elif b["kind"] == "OMEGA_BLAST":
                            em["alive"] = False
                            p["omega_zone"] = 0
                            state["shake"] = 0.5
                            play_sfx(state, "bomb")
                            state["banner_text"] = f"{em['name']} ZNEUTRALIZOWANY!"
                            state["banner_timer"] = 4.0
                            spawn_particles(state, em["x"] + 16, em["y"] + 30, (255, 215, 55), 60, 480)
                    else:
                        em["vx"] *= 0.45
                        spawn_particles(state, b["x"], b["y"], (0, 235, 255), 5, 140)
                    break

        if not consumed:
            for en in state["enemies"]:
                if not en["alive"]:
                    continue
                en_rect = pygame.Rect(int(en["x"]), int(en["y"]), 28, 28)
                if b_rect.colliderect(en_rect):
                    mult = 2.0 if en["stun"] > 0 else 1.0
                    en["hp"] -= b["dmg"] * mult
                    if not b.get("pierce"):
                        consumed = True
                    spawn_particles(state, b["x"], b["y"], (70, 255, 130) if b.get("pierce") else (190, 90, 255), 8, 180)
                    if en["hp"] <= 0:
                        en["alive"] = False
                        state["kills"] += 1
                        state["drops"].append({"x": en["x"] + 14, "y": en["y"] + 14, "kind": random.choice(["HP", "MISSILE"]), "life": 12.0})
                    if consumed:
                        break

        if not consumed:
            for bs in state["bosses"]:
                if not bs["alive"]:
                    continue
                boss_rect = pygame.Rect(int(bs["x"]), int(bs["y"]), bs["w"], bs["h"])
                if b_rect.colliderect(boss_rect):
                    bs["hp"] -= b["dmg"]
                    consumed = True
                    spawn_particles(state, b["x"], b["y"], (255, 120, 220), 10, 230)
                    if bs["hp"] <= 0:
                        bs["alive"] = False
                        state["kills"] += 1
                        state["shake"] = 0.55
                        play_sfx(state, "bomb")
                        state["banner_text"] = f"{bs['name']} POKONANY!"
                        state["banner_timer"] = 5.0
                        spawn_particles(state, bs["x"] + bs["w"] * 0.5, bs["y"] + bs["h"] * 0.5, (255, 210, 60), 65, 500)
                    break

        if consumed:
            state["bullets"].remove(b)

    for eb in state["enemy_bullets"][:]:
        eb["x"] += eb["vx"] * dt
        eb["y"] += eb["vy"] * dt
        if is_solid_tile(state, int(eb["x"] // TILE), int(eb["y"] // TILE)):
            state["enemy_bullets"].remove(eb)
            continue
        eb_rect = pygame.Rect(int(eb["x"] - eb["r"]), int(eb["y"] - eb["r"]), eb["r"] * 2, eb["r"] * 2)
        if eb_rect.colliderect(p_rect):
            if p["screw_active"]:
                spawn_particles(state, eb["x"], eb["y"], (70, 255, 130), 8, 180)
                state["enemy_bullets"].remove(eb)
            elif p["invuln_timer"] <= 0 and p["dash_timer"] <= 0:
                p["hp"] = max(0, p["hp"] - 16)
                p["invuln_timer"] = 0.75
                state["shake"] = 0.16
                play_sfx(state, "hit")
                state["enemy_bullets"].remove(eb)
                if p["hp"] <= 0:
                    state["status"] = "GAMEOVER"

    for dr in state["drops"][:]:
        dr["life"] -= dt
        if dr["life"] <= 0:
            state["drops"].remove(dr)
            continue
        if p_rect.colliderect(pygame.Rect(int(dr["x"] - 10), int(dr["y"] - 10), 20, 20)):
            if dr["kind"] == "HP":
                p["hp"] = min(p["max_hp"], p["hp"] + 15)
            else:
                p["missiles"] = min(p["max_missiles"], p["missiles"] + 3)
            state["drops"].remove(dr)

    for pt in state["particles"][:]:
        pt["x"] += pt["vx"] * dt
        pt["y"] += pt["vy"] * dt
        pt["life"] -= dt
        if pt["life"] <= 0:
            state["particles"].remove(pt)

    target_cam_x = p["x"] + p["facing"] * 110 - WIDTH * 0.45
    target_cam_y = p["y"] - HEIGHT * 0.52
    target_cam_x = max(0.0, min(MAP_COLS * TILE - WIDTH, target_cam_x))
    target_cam_y = max(0.0, min(MAP_ROWS * TILE - HEIGHT, target_cam_y))
    lerp = min(1.0, dt * 10.0)
    state["cam_x"] += (target_cam_x - state["cam_x"]) * lerp
    state["cam_y"] += (target_cam_y - state["cam_y"]) * lerp


def respawn_at_checkpoint(state):
    cp = state["checkpoint"]
    p = state["player"]
    p["x"] = cp["x"]
    p["y"] = cp["y"]
    p["w"] = 28
    p["h"] = 44
    p["vx"] = 0.0
    p["vy"] = 0.0
    p["is_morph"] = False
    p["cloaked"] = False
    p["speed_active"] = False
    p["screw_active"] = False
    p["run_time"] = 0.0
    p["omega_zone"] = 0
    p["dash_timer"] = 0.0
    p["melee_timer"] = 0.0
    p["magnet_detach"] = 0.0
    p["hp"] = cp["hp"]
    p["missiles"] = cp["missiles"]
    p["invuln_timer"] = 1.4
    state["counter_window"] = 0.0

    for em in state["emmis"]:
        if em["alive"]:
            em["state"] = "PATROL"
            for cu in state["central_units"]:
                if cu["id"] == em["id"] and not cu["alive"]:
                    cu["alive"] = True
                    cu["hp"] = cu["max_hp"]

    state["status"] = "PLAYING"


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    except pygame.error:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))

    pygame.display.set_caption("Metroid Dread: Artaria, Cataris & Itorash 120Hz")
    clock = pygame.time.Clock()
    font_ui = pygame.font.SysFont("monospace", 16, bold=True)
    font_big = pygame.font.SysFont("monospace", 27, bold=True)

    assets = build_pixel_assets()
    sounds = build_synth_sounds()
    state = create_new_game(assets, sounds)
    active_fingers = {}
    use_touch = False
    prev_controls = {k: False for k in state["buttons"]}

    while True:
        raw_dt = clock.tick(TARGET_FPS) / 1000.0
        dt = min(raw_dt, 0.05)
        fps_now = clock.get_fps()
        frame_ms = raw_dt * 1000.0

        if state["shake"] > 0:
            state["shake"] = max(0.0, state["shake"] - dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION):
                use_touch = True
                active_fingers.pop("mouse", None)
                fx, fy = event.x * WIDTH, event.y * HEIGHT
                active_fingers[event.finger_id] = (fx, fy)
                if event.type == pygame.FINGERDOWN:
                    if state["status"] == "GAMEOVER":
                        respawn_at_checkpoint(state)
                    elif state["status"] == "VICTORY":
                        state = create_new_game(assets, sounds)
                    elif state["buttons"]["MAP"].collidepoint(fx, fy):
                        state["status"] = "PLAYING" if state["status"] == "MAP_VIEW" else "MAP_VIEW"
            elif event.type == pygame.FINGERUP:
                if event.finger_id in active_fingers:
                    active_fingers.pop(event.finger_id, None)
                elif active_fingers:
                    fx, fy = event.x * WIDTH, event.y * HEIGHT
                    closest_id = min(
                        active_fingers.keys(),
                        key=lambda k: math.hypot(active_fingers[k][0] - fx, active_fingers[k][1] - fy),
                    )
                    active_fingers.pop(closest_id, None)

            elif event.type == pygame.MOUSEBUTTONDOWN and not use_touch:
                fx, fy = event.pos
                active_fingers["mouse"] = (fx, fy)
                if state["status"] == "GAMEOVER":
                    respawn_at_checkpoint(state)
                elif state["status"] == "VICTORY":
                    state = create_new_game(assets, sounds)
                elif state["buttons"]["MAP"].collidepoint(fx, fy):
                    state["status"] = "PLAYING" if state["status"] == "MAP_VIEW" else "MAP_VIEW"
            elif event.type == pygame.MOUSEMOTION and not use_touch and "mouse" in active_fingers:
                active_fingers["mouse"] = event.pos
            elif event.type == pygame.MOUSEBUTTONUP and not use_touch:
                active_fingers.pop("mouse", None)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_m:
                    if state["status"] in ("PLAYING", "MAP_VIEW"):
                        state["status"] = "PLAYING" if state["status"] == "MAP_VIEW" else "MAP_VIEW"
                elif event.key == pygame.K_r:
                    state = create_new_game(assets, sounds)

        keys = pygame.key.get_pressed()
        controls = {
            "LEFT": keys[pygame.K_a] or keys[pygame.K_LEFT],
            "RIGHT": keys[pygame.K_d] or keys[pygame.K_RIGHT],
            "JUMP": keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE],
            "DASH": keys[pygame.K_LSHIFT] or keys[pygame.K_k],
            "BEAM": keys[pygame.K_j] or keys[pygame.K_z],
            "CHARGE": keys[pygame.K_h] or keys[pygame.K_v],
            "MISSILE": keys[pygame.K_l] or keys[pygame.K_x],
            "UP SHOT": keys[pygame.K_i] or keys[pygame.K_u],
            "MORPH": keys[pygame.K_s] or keys[pygame.K_DOWN],
            "MELEE": keys[pygame.K_e] or keys[pygame.K_c],
            "CLOAK": keys[pygame.K_q],
            "MAP": False,
        }

        for btn_name, rect in state["buttons"].items():
            if btn_name == "MAP":
                continue
            for fx, fy in active_fingers.values():
                if rect.collidepoint(fx, fy):
                    controls[btn_name] = True

        triggers = {k: (controls[k] and not prev_controls[k]) for k in controls}
        prev_controls = controls.copy()

        if state["status"] == "PLAYING":
            sim_dt = dt * 0.35 if state["counter_window"] > 0 else dt
            if state["counter_window"] > 0:
                state["counter_window"] = max(0.0, state["counter_window"] - dt)
                if state["counter_window"] == 0.0:
                    p = state["player"]
                    p["hp"] = max(0, p["hp"] - 65)
                    p["invuln_timer"] = 1.2
                    p["vx"] = -p["facing"] * 380.0
                    p["vy"] = -280.0
                    state["shake"] = 0.25
                    play_sfx(state, "hit")
                    if p["hp"] <= 0:
                        state["status"] = "GAMEOVER"

            state["time"] += sim_dt
            update_game(state, sim_dt, controls, triggers)

        draw_game(screen, state, fps_now, frame_ms, controls, font_ui, font_big)
        pygame.display.flip()


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        _write_crash_log(traceback.format_exc())
        raise

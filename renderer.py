import math
import random
import pygame
from settings import WIDTH, HEIGHT, TILE, MAP_COLS, MAP_ROWS


def draw_full_map_overlay(surface, state, font_ui, font_big):
    surface.blit(state["assets"]["dark_overlay"], (0, 0))

    scale = 5
    ox = (WIDTH - MAP_COLS * scale) // 2
    oy = 135

    pygame.draw.rect(surface, (0, 210, 255), (ox - 6, oy - 6, MAP_COLS * scale + 12, MAP_ROWS * scale + 12), 2)
    scaled_map = pygame.transform.scale(state["minimap_surf"], (MAP_COLS * scale, MAP_ROWS * scale))
    surface.blit(scaled_map, (ox, oy))

    for sv in state["save_stations"]:
        pygame.draw.rect(surface, (0, 255, 160), (ox + sv["col"] * scale, oy + sv["row"] * scale, scale, scale))

    for pk in state["pickups"]:
        if not pk["taken"]:
            pygame.draw.circle(surface, (255, 215, 55), (ox + pk["col"] * scale + 2, oy + pk["row"] * scale + 2), 3)

    p = state["player"]
    sx = ox + int((p["x"] // TILE) * scale) + 2
    sy = oy + int((p["y"] // TILE) * scale) + 2
    if int(state["time"] * 8) % 2 == 0:
        pygame.draw.circle(surface, (255, 65, 55), (sx, sy), 5)

    title = font_big.render("MAPA ŚWIATA ZDR: ARTARIA + CATARIS + ITORASH", True, (0, 235, 255))
    legend = font_ui.render("CZERWONY: Samus  |  ZIELONY: Save  |  ZŁOTY: Ulepszenia  |  NIEBIESKI: Speed Booster", True, (210, 230, 245))
    surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 48))
    surface.blit(legend, (WIDTH // 2 - legend.get_width() // 2, oy + MAP_ROWS * scale + 24))


def draw_game(surface, state, fps_now, frame_ms, active_controls, font_ui, font_big):
    assets = state["assets"]
    ox = (random.randint(-5, 5) if state["shake"] > 0 else 0) - int(state["cam_x"])
    oy = (random.randint(-5, 5) if state["shake"] > 0 else 0) - int(state["cam_y"])

    in_itorash = state["player"]["x"] >= 178 * TILE
    in_cataris = 117 * TILE <= state["player"]["x"] < 178 * TILE
    if in_itorash:
        surface.fill((14, 12, 22))
        grid_col = (34, 28, 48)
    elif in_cataris:
        surface.fill((16, 7, 9))
        grid_col = (34, 14, 18)
    else:
        surface.fill((5, 9, 17))
        grid_col = (11, 20, 32)

    start_gx = (int(state["cam_x"] * 0.4) // 64) * 64
    for gx in range(start_gx, start_gx + WIDTH + 128, 64):
        sx = gx - int(state["cam_x"] * 0.4)
        pygame.draw.line(surface, grid_col, (sx, 0), (sx, HEIGHT), 1)
    start_gy = (int(state["cam_y"] * 0.4) // 64) * 64
    for gy in range(start_gy, start_gy + HEIGHT + 128, 64):
        sy = gy - int(state["cam_y"] * 0.4)
        pygame.draw.line(surface, grid_col, (0, sy), (WIDTH, sy), 1)

    c_start = max(0, int(state["cam_x"] // TILE) - 1)
    c_end = min(MAP_COLS, int((state["cam_x"] + WIDTH) // TILE) + 2)
    r_start = max(0, int(state["cam_y"] // TILE) - 1)
    r_end = min(MAP_ROWS, int((state["cam_y"] + HEIGHT) // TILE) + 2)

    tile_map = {
        "S": assets["tile_rock"],
        "T": assets["tile_tech"],
        "E": assets["tile_emmi"],
        "V": assets["tile_lava"],
        "P": assets["tile_tunnel"],
        "X": assets["tile_bomb"],
        "M": assets["tile_magnet"],
        "B": assets["tile_speed"],
        "I": assets["tile_itorash"],
    }
    tile_blits = []
    for r in range(r_start, r_end):
        py = r * TILE + oy
        row_data = state["grid"][r]
        for c in range(c_start, c_end):
            img = tile_map.get(row_data[c])
            if img is not None:
                tile_blits.append((img, (c * TILE + ox, py)))
    if tile_blits:
        surface.blits(tile_blits, doreturn=False)

    for d in state["doors"]:
        if d["open"]:
            continue
        dx, dy = d["col"] * TILE + ox + 8, d["row"] * TILE + oy
        if d["type"] == "BLUE":
            col = (0, 220, 255)
        elif d["type"] == "MISSILE":
            col = (255, 55, 55)
        elif d["type"] == "PLASMA":
            col = (70, 255, 120)
        else:
            col = (235, 245, 255)
        pygame.draw.rect(surface, col, (dx, dy, 16, TILE * 3), border_radius=4)
        pygame.draw.rect(surface, (255, 255, 255), (dx + 4, dy + 6, 8, TILE * 3 - 12), 2)

    for hd in state["h_doors"]:
        if hd["open"]:
            continue
        hx, hy = hd["col"] * TILE + ox, hd["row"] * TILE + oy + 8
        pulse = 180 + int(75 * math.sin(state["time"] * 8))
        pygame.draw.rect(surface, (0, pulse, 255), (hx, hy, hd["w"] * TILE, 16), border_radius=4)

    for sv in state["save_stations"]:
        surface.blit(assets["station_pad"], (sv["col"] * TILE + ox, sv["row"] * TILE + oy))

    for pk in state["pickups"]:
        if pk["taken"]:
            continue
        if not (c_start - 2 <= pk["col"] <= c_end + 2 and r_start - 2 <= pk["row"] <= r_end + 2):
            continue
        bob = int(math.sin(state["time"] * 5 + pk["col"]) * 3)
        px, py = pk["col"] * TILE + ox, pk["row"] * TILE + oy + bob
        if pk["type"] == "ETANK":
            surface.blit(assets["pickup_etank"], (px, py))
        elif pk["type"] in ("MISSILE_MAIN", "MTANK"):
            surface.blit(assets["pickup_missile"], (px, py))
        else:
            surface.blit(assets["pickup_ability"], (px, py))

    for cu in state["central_units"]:
        if cu["alive"]:
            surface.blit(assets["central_unit"], (int(cu["x"] - 24 + ox), int(cu["y"] - 24 + oy)))

    for en in state["enemies"]:
        if en["alive"]:
            ex, ey = int(en["x"] + ox), int(en["y"] + oy)
            surface.blit(assets[en["type"]], (ex, ey))
            if en["windup"] > 0.35 and en["stun"] <= 0:
                pygame.draw.circle(surface, (70, 255, 120), (ex + 14, ey + 14), 22, 3)

    for bs in state["bosses"]:
        if bs["alive"]:
            spr_key = f"{bs['id']}_{'r' if bs['facing'] == 1 else 'l'}"
            surface.blit(assets[spr_key], (int(bs["x"] + ox), int(bs["y"] + oy)))
            bw = int(bs["w"] * (bs["hp"] / bs["max_hp"]))
            pygame.draw.rect(surface, (40, 15, 25), (int(bs["x"] + ox), int(bs["y"] + oy - 14), bs["w"], 7))
            pygame.draw.rect(surface, (255, 200, 55) if bs["id"] == "raven_beak" else (255, 65, 110), (int(bs["x"] + ox), int(bs["y"] + oy - 14), bw, 7))

    for bm in state["bombs"]:
        bx, by = int(bm["x"] + ox), int(bm["y"] + oy)
        r = 6 + int((1.05 - bm["timer"]) * 6)
        pygame.draw.circle(surface, (255, 210, 55), (bx, by), r, 2)
        pygame.draw.circle(surface, (255, 95, 35), (bx, by), 4)

    for dr in state["drops"]:
        col = (0, 255, 165) if dr["kind"] == "HP" else (255, 110, 50)
        pygame.draw.circle(surface, col, (int(dr["x"] + ox), int(dr["y"] + oy)), 6)

    p = state["player"]
    for g in p["ghosts"]:
        pygame.draw.rect(surface, (0, 210, 255), (int(g["x"] + ox), int(g["y"] + oy), p["w"], p["h"]), 2, border_radius=5)

    if p["invuln_timer"] <= 0 or int(state["time"] * 24) % 2 == 0:
        px, py = int(p["x"] + ox), int(p["y"] + oy)
        if p["is_morph"]:
            key = "morph_1" if int(state["time"] * 12) % 2 == 0 else "morph_2"
        else:
            side = "r" if p["facing"] == 1 else "l"
            if not p["on_ground"] and not p["on_magnet"]:
                key = f"samus_jump_{side}"
            elif abs(p["vx"]) > 20 or p["on_magnet"]:
                if p["omega_zone"] > 0:
                    key = f"samus_omega_run_{side}" if int(p["anim_timer"]) % 2 == 0 else f"samus_omega_{side}"
                else:
                    key = f"samus_run1_{side}" if int(p["anim_timer"]) % 2 == 0 else f"samus_run2_{side}"
            else:
                key = f"samus_omega_{side}" if p["omega_zone"] > 0 else f"samus_idle_{side}"

        spr = assets[f"{key}_cloak" if p["cloaked"] else key]
        surface.blit(spr, (px - 2, py - 2))

        if p["speed_active"]:
            pygame.draw.rect(surface, (0, 235, 255), (px - 3, py - 3, p["w"] + 6, p["h"] + 6), 2, border_radius=8)
        if p["screw_active"]:
            pygame.draw.circle(surface, (70, 255, 130), (px + p["w"] // 2, py + p["h"] // 2), 28, 3)

        if p["melee_timer"] > 0:
            mx = px + (p["w"] + 8 if p["facing"] == 1 else -8)
            pygame.draw.circle(surface, (70, 255, 120), (mx, py + 20), 22, 3)

    for em in state["emmis"]:
        if not em["alive"]:
            continue
        ex, ey = int(em["x"] + ox), int(em["y"] + oy)
        if em["state"] != "STUNNED":
            cone_x = ex + 16 + em["facing"] * 260
            cone_col = (55, 18, 28) if em["state"] == "CHASE" else (14, 34, 48)
            pygame.draw.polygon(surface, cone_col, [(ex + 16, ey + 10), (cone_x, ey - 65), (cone_x, ey + 85)])

        side = "r" if em["facing"] == 1 else "l"
        frame = "1" if int(state["time"] * 8) % 2 == 0 else "2"
        if em["skin"] == "green":
            prefix = "emmi_g"
        elif em["skin"] == "yellow":
            prefix = "emmi_y"
        else:
            prefix = "emmi_"
        surface.blit(assets[f"{prefix}{frame}_{side}"], (ex - 2, ey - 2))

        if state["counter_window"] > 0 and state["counter_emmi_id"] == em["id"]:
            ring_r = int(24 + state["counter_window"] * 170)
            pygame.draw.circle(surface, (255, 205, 45), (ex + 16, ey + 24), ring_r, 4)
            ptxt = font_big.render("PARRY! [BEAM / MELEE]", True, (255, 205, 45))
            surface.blit(ptxt, (ex - 85, ey - 54))

    for b in state["bullets"]:
        pygame.draw.circle(surface, b["color"], (int(b["x"] + ox), int(b["y"] + oy)), b["r"])
    for eb in state["enemy_bullets"]:
        pygame.draw.circle(surface, (255, 55, 85), (int(eb["x"] + ox), int(eb["y"] + oy)), eb["r"])
    for pt in state["particles"]:
        pygame.draw.circle(surface, pt["color"], (int(pt["x"] + ox), int(pt["y"] + oy)), pt["size"])

    # --- GÓRNY HUD ---
    pygame.draw.rect(surface, (6, 12, 22), (0, 0, WIDTH, 38))
    abilities = []
    if p["has_flash"]:
        abilities.append("FLASH")
    if p["has_charge"]:
        abilities.append("CHARGE")
    if p["has_varia"]:
        abilities.append("VARIA")
    if p["has_bombs"]:
        abilities.append("BOMBS")
    if p["has_magnet"]:
        abilities.append("MAGNET")
    if p["has_cloak"]:
        abilities.append("CLOAK")
    if p["has_speed"]:
        abilities.append("SPEED")
    if p["has_plasma"]:
        abilities.append("PLASMA")
    if p["has_super"]:
        abilities.append("SUPER")
    if p["has_screw"]:
        abilities.append("SCREW")
    if p["omega_zone"] > 0:
        abilities.append("OMEGA")
    ab_str = " | ".join(abilities) if abilities else "POWER SUIT"

    sector = "ITORASH" if in_itorash else ("CATARIS" if in_cataris else "ARTARIA")
    hud_l = f"[{sector}] HP: {p['hp']}/{p['max_hp']}  RAK: {p['missiles']}/{p['max_missiles']}  AEION: {int(p['aeion'])}%  [{ab_str}]"
    surface.blit(font_ui.render(hud_l, True, (0, 240, 255)), (14, 9))

    fps_txt = font_ui.render(f"{int(fps_now)} FPS ({frame_ms:.1f}ms)", True, (255, 210, 60))
    surface.blit(fps_txt, (WIDTH - fps_txt.get_width() - 14, 9))

    if state["banner_timer"] > 0:
        b_surf = font_ui.render(state["banner_text"], True, (255, 230, 120))
        pygame.draw.rect(surface, (10, 20, 34), (16, 44, b_surf.get_width() + 20, 28), border_radius=6)
        surface.blit(b_surf, (26, 48))

    # --- PRZYCISKI DOTYKOWE + SZYBKA MINIMAPA ---
    shot_colors = {
        "BEAM": (70, 255, 130) if p["has_plasma"] else (0, 240, 200),
        "CHARGE": (0, 215, 255),
        "MISSILE": (70, 255, 110) if p["has_super"] else (255, 110, 55),
        "UP SHOT": (255, 215, 70),
    }

    for name, rect in state["buttons"].items():
        if name == "MAP":
            pygame.draw.rect(surface, (8, 16, 28), rect, border_radius=8)
            pygame.draw.rect(surface, (0, 210, 255), rect, 2, border_radius=8)
            mx0, my0 = rect.x + 6, rect.y + 24
            cam_mm_x = max(0, min(MAP_COLS - 160, int((p["x"] / TILE) - 80)))
            surface.blit(state["minimap_surf"], (mx0, my0), (cam_mm_x, 0, 160, MAP_ROWS))
            pygame.draw.circle(surface, (255, 65, 55), (int(mx0 + (p["x"] / TILE) - cam_mm_x), int(my0 + (p["y"] / TILE))), 3)
            m_lbl = font_ui.render("MAPA ZDR [M]", True, (0, 235, 255))
            surface.blit(m_lbl, (rect.x + 8, rect.y + 3))
            continue

        pressed = active_controls.get(name, False) or (name == "CLOAK" and p["cloaked"])
        base_col = shot_colors.get(name, (0, 235, 255) if pressed else (45, 85, 115))
        draw_col = base_col if (pressed or name in shot_colors) else (45, 85, 115)
        pygame.draw.rect(surface, draw_col, rect, 3 if not pressed else 0, border_radius=15)

        if name == "BEAM" and p["is_morph"]:
            label_text = "BOMB"
        elif name == "BEAM" and p["has_plasma"]:
            label_text = "PLASMA"
        elif name == "CHARGE" and p["omega_zone"] > 0:
            label_text = "OMEGA"
        elif name == "MISSILE" and p["has_super"]:
            label_text = "SUPER"
        else:
            label_text = name

        txt_col = (5, 9, 17) if pressed else (base_col if name in shot_colors else (195, 235, 250))
        lbl = font_ui.render(label_text, True, txt_col)
        surface.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))

    if state["status"] == "MAP_VIEW":
        draw_full_map_overlay(surface, state, font_ui, font_big)
    elif state["status"] in ("VICTORY", "GAMEOVER"):
        surface.blit(assets["dark_overlay"], (0, 0))
        if state["status"] == "VICTORY":
            t1 = font_big.render("PLANETA ZDR WYZWOLONA — RAVEN BEAK POKONANY!", True, (255, 210, 55))
            t2 = font_ui.render(f"Czas: {state['time']:.1f} s  |  Pokonani wrogowie: {state['kills']}  |  Parowania: {state['parries']}", True, (0, 240, 255))
            t3 = font_ui.render("Dotknij ekranu lub naciśnij R, aby zagrać od nowa", True, (220, 235, 245))
        else:
            t1 = font_big.render("SAMUS POKONANA NA PLANECIE ZDR", True, (255, 50, 75))
            t2 = font_ui.render("Dotknij ekranu, aby wczytać ostatnią STACJĘ ZAPISU (lub R = nowa gra)", True, (220, 235, 245))
            t3 = font_ui.render("Wskazówka: W Itorash użyj Speed Boostera, Plasma Beam oraz Screw Attack!", True, (0, 235, 255))
        surface.blit(t1, (WIDTH // 2 - t1.get_width() // 2, HEIGHT // 2 - 55))
        surface.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2 + 5))
        surface.blit(t3, (WIDTH // 2 - t3.get_width() // 2, HEIGHT // 2 + 45))

from settings import TILE, MAP_COLS, MAP_ROWS


def get_minimap_color(ch):
    if ch == "S":
        return (36, 56, 78)
    if ch == "T":
        return (55, 85, 115)
    if ch == "E":
        return (155, 175, 195)
    if ch == "P":
        return (150, 65, 230)
    if ch == "V":
        return (245, 80, 25)
    if ch == "M":
        return (0, 210, 255)
    if ch == "X":
        return (255, 195, 45)
    if ch == "B":
        return (65, 145, 255)
    if ch == "I":
        return (235, 195, 85)
    return (12, 22, 34)


def build_world():
    grid = [["." for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]

    def fill_rect(c1, r1, c2, r2, ch):
        for r in range(max(0, r1), min(MAP_ROWS, r2 + 1)):
            for c in range(max(0, c1), min(MAP_COLS, c2 + 1)):
                grid[r][c] = ch

    # Zewnętrzna skorupa
    fill_rect(0, 0, MAP_COLS - 1, 1, "S")
    fill_rect(0, MAP_ROWS - 2, MAP_COLS - 1, MAP_ROWS - 1, "S")
    fill_rect(0, 0, 1, MAP_ROWS - 1, "S")
    fill_rect(MAP_COLS - 2, 0, MAP_COLS - 1, MAP_ROWS - 1, "S")

    # =========================================================================
    # REGION 1: ARTARIA (Cols 2..117, Rows 4..47)
    # =========================================================================
    fill_rect(2, 30, 24, 31, "S")
    fill_rect(2, 38, 24, 41, "S")
    fill_rect(10, 35, 13, 35, "T")
    fill_rect(24, 30, 24, 34, "S")

    # Centralna Artaria - Główny Szyb
    fill_rect(25, 43, 52, 45, "S")
    fill_rect(25, 20, 52, 20, "S")
    fill_rect(26, 37, 34, 37, "T")
    fill_rect(38, 35, 47, 35, "T")
    fill_rect(27, 31, 35, 31, "T")
    fill_rect(40, 28, 51, 28, "T")
    fill_rect(25, 26, 33, 26, "T")
    fill_rect(34, 40, 44, 41, "P")
    fill_rect(52, 20, 52, 34, "S")
    fill_rect(52, 38, 52, 43, "S")

    # Górno-Zachodnia Świątynia Chozo (Flash Shift)
    fill_rect(2, 18, 24, 19, "T")
    fill_rect(2, 27, 24, 29, "T")
    fill_rect(24, 18, 24, 23, "T")
    fill_rect(14, 24, 19, 24, "T")
    fill_rect(4, 23, 9, 23, "T")

    # Strefa E.M.M.I. 01
    fill_rect(53, 23, 82, 24, "E")
    fill_rect(53, 38, 82, 42, "E")
    fill_rect(56, 34, 65, 34, "E")
    fill_rect(69, 31, 78, 31, "E")
    fill_rect(55, 28, 66, 28, "E")
    fill_rect(72, 28, 81, 28, "E")
    fill_rect(72, 25, 72, 26, "E")
    fill_rect(82, 23, 82, 34, "E")

    # Wschodnia Świątynia Chozo (Charge Beam + szyb do Górnej Artarii)
    fill_rect(83, 38, 117, 42, "T")
    fill_rect(83, 23, 90, 23, "T")
    fill_rect(94, 23, 117, 23, "T")
    fill_rect(88, 34, 96, 34, "T")
    fill_rect(100, 31, 114, 31, "T")
    fill_rect(90, 27, 97, 27, "T")
    fill_rect(84, 25, 89, 25, "T")

    # Otwarty wlot tunelu Morph Ball -> Energy Tank #2
    fill_rect(101, 38, 101, 40, ".")
    fill_rect(102, 38, 114, 39, "P")
    fill_rect(101, 41, 114, 42, "T")
    fill_rect(102, 40, 113, 40, ".")

    # Górna Strefa E.M.M.I. 02 (Varia Suit)
    fill_rect(30, 4, 115, 5, "E")
    fill_rect(30, 21, 90, 22, "E")
    fill_rect(94, 21, 115, 22, "E")
    fill_rect(114, 4, 115, 22, "E")
    fill_rect(46, 16, 72, 16, "E")
    fill_rect(78, 16, 106, 16, "E")
    fill_rect(56, 10, 86, 10, "E")
    fill_rect(62, 18, 70, 19, "P")
    fill_rect(44, 10, 53, 10, "E")
    fill_rect(53, 6, 53, 8, "E")
    fill_rect(43, 6, 43, 17, "E")
    fill_rect(30, 6, 31, 21, "T")
    fill_rect(36, 17, 41, 17, "T")
    fill_rect(31, 13, 40, 13, "T")

    # Głęboki Rdzeń Termiczny Artarii (Corpius + platforma powrotna)
    fill_rect(85, 38, 88, 45, ".")
    fill_rect(86, 42, 88, 42, "T")
    fill_rect(53, 42, 84, 42, "S")
    fill_rect(89, 42, 117, 42, "S")
    fill_rect(53, 46, 117, 47, "S")
    fill_rect(64, 45, 71, 45, "V")
    fill_rect(77, 45, 83, 45, "V")
    fill_rect(92, 45, 97, 45, "V")
    fill_rect(66, 44, 69, 44, "T")
    fill_rect(79, 44, 81, 44, "T")

    # Ściana graniczna Artaria / Cataris
    fill_rect(117, 2, 117, 42, "S")
    fill_rect(117, 46, 117, 57, "S")

    # =========================================================================
    # REGION 2: CATARIS — REAKTOR TERMICZNY (Cols 118..178, Rows 4..54)
    # =========================================================================
    fill_rect(118, 46, 148, 47, "T")
    fill_rect(118, 34, 148, 35, "T")
    fill_rect(126, 42, 134, 42, "T")
    fill_rect(137, 39, 146, 39, "T")

    # Tunel bloków bombowych ('X')
    fill_rect(148, 35, 149, 44, "T")
    fill_rect(148, 45, 149, 45, "X")

    # Pionowy szyb ze ścianami Spider Magnet ('M')
    fill_rect(150, 47, 162, 48, "T")
    fill_rect(163, 12, 163, 17, "T")
    fill_rect(162, 21, 163, 47, "T")
    fill_rect(150, 10, 163, 11, "T")
    fill_rect(150, 12, 150, 36, "M")
    fill_rect(161, 24, 161, 45, "M")
    fill_rect(153, 38, 158, 38, "T")
    fill_rect(153, 28, 158, 28, "T")
    fill_rect(153, 18, 159, 18, "T")

    # Górna Strefa E.M.M.I. 03
    fill_rect(118, 4, 177, 5, "E")
    fill_rect(118, 21, 149, 22, "E")
    fill_rect(163, 21, 177, 22, "E")
    fill_rect(124, 16, 146, 16, "E")
    fill_rect(154, 15, 172, 15, "E")
    fill_rect(132, 10, 158, 10, "E")
    fill_rect(119, 10, 128, 10, "E")
    fill_rect(128, 6, 128, 8, "E")

    # Szyb zejścia i powrotu do Areny Bossa KRAIDA + Winda do Itorash
    fill_rect(118, 53, 178, 54, "S")
    fill_rect(164, 25, 171, 25, "T")
    fill_rect(167, 30, 175, 30, "T")
    fill_rect(164, 34, 171, 34, "T")
    fill_rect(167, 38, 175, 38, "T")
    fill_rect(164, 42, 171, 42, "T")
    fill_rect(164, 46, 171, 46, "T")
    fill_rect(169, 49, 175, 49, "T")
    fill_rect(134, 52, 148, 52, "V")
    fill_rect(136, 50, 146, 50, "T")
    fill_rect(122, 49, 131, 49, "T")

    # Ściana graniczna Cataris / Itorash
    fill_rect(178, 2, 178, 48, "S")
    fill_rect(178, 53, 178, 57, "S")

    # =========================================================================
    # REGION 3: ITORASH — LATAJĄCA TWIERDZA CHOZO (Cols 179..242, Rows 4..55)
    # =========================================================================
    fill_rect(179, 53, 242, 55, "I")
    fill_rect(179, 41, 232, 42, "I")
    fill_rect(185, 49, 193, 49, "I")
    fill_rect(198, 46, 207, 46, "I")
    fill_rect(212, 49, 220, 49, "I")

    # Ściana bloków Speed Booster ('B')
    fill_rect(232, 43, 232, 49, "I")
    fill_rect(232, 50, 232, 52, "B")

    # Pionowy Szyb Wznoszący Itorash
    fill_rect(233, 38, 238, 38, "I")
    fill_rect(236, 33, 241, 33, "I")
    fill_rect(233, 28, 238, 28, "I")
    fill_rect(236, 23, 241, 23, "I")
    fill_rect(233, 18, 238, 18, "I")

    # Środkowy Poziom: Strefa E.M.M.I. 04SB + Chozo Soldier + Plasma Beam
    fill_rect(179, 23, 232, 24, "E")
    fill_rect(179, 39, 232, 40, "E")
    fill_rect(180, 25, 180, 38, "E")
    fill_rect(187, 35, 198, 35, "E")
    fill_rect(205, 31, 217, 31, "E")
    fill_rect(190, 28, 201, 28, "E")
    fill_rect(218, 27, 228, 27, "E")

    # Górna Komnata Tronowa Raven Beaka
    fill_rect(179, 4, 242, 5, "I")
    fill_rect(179, 21, 232, 22, "I")
    fill_rect(180, 6, 180, 20, "I")
    fill_rect(189, 16, 198, 16, "I")
    fill_rect(206, 14, 216, 14, "I")
    fill_rect(222, 16, 230, 16, "I")

    doors = [
        {"col": 24, "row": 35, "type": "BLUE", "open": False, "timer": 0.0},
        {"col": 24, "row": 24, "type": "BLUE", "open": False, "timer": 0.0},
        {"col": 52, "row": 35, "type": "MISSILE", "open": False, "timer": 0.0},
        {"col": 82, "row": 35, "type": "EMMI", "open": False, "timer": 0.0},
        {"col": 43, "row": 18, "type": "EMMI", "open": False, "timer": 0.0},
        {"col": 84, "row": 43, "type": "MISSILE", "open": False, "timer": 0.0},
        {"col": 117, "row": 43, "type": "BLUE", "open": False, "timer": 0.0},
        {"col": 163, "row": 18, "type": "EMMI", "open": False, "timer": 0.0},
        {"col": 178, "row": 50, "type": "MISSILE", "open": False, "timer": 0.0},
        {"col": 232, "row": 35, "type": "EMMI", "open": False, "timer": 0.0},
        {"col": 232, "row": 18, "type": "PLASMA", "open": False, "timer": 0.0},
    ]
    h_doors = [
        {"col": 91, "row": 22, "w": 3, "type": "CHARGE", "open": False},
    ]

    pickups = [
        {"id": "MAP_STATION", "type": "MAP", "col": 14, "row": 37, "taken": False, "label": "MAPA PLANETY ZDR (ARTARIA / CATARIS / ITORASH) POBRANA"},
        {"id": "ETANK_1", "type": "ETANK", "col": 47, "row": 42, "taken": False, "label": "ENERGY TANK (+100 MAX HP)"},
        {"id": "MISSILE_LAUNCHER", "type": "MISSILE_MAIN", "col": 48, "row": 27, "taken": False, "label": "MISSILE LAUNCHER (+15 RAKIET)"},
        {"id": "FLASH_SHIFT", "type": "FLASH", "col": 6, "row": 22, "taken": False, "label": "FLASH SHIFT (FAZOWY DASH)"},
        {"id": "MTANK_1", "type": "MTANK", "col": 18, "row": 23, "taken": False, "label": "MISSILE TANK (+5 RAKIET)"},
        {"id": "CHARGE_BEAM", "type": "CHARGE", "col": 109, "row": 30, "taken": False, "label": "CHARGE BEAM ODBLOKOWANY"},
        {"id": "ETANK_2", "type": "ETANK", "col": 112, "row": 40, "taken": False, "label": "ENERGY TANK (+100 MAX HP)"},
        {"id": "VARIA_SUIT", "type": "VARIA", "col": 34, "row": 12, "taken": False, "label": "VARIA SUIT (ODPORNOŚĆ TERMICZNA)"},
        {"id": "MTANK_2", "type": "MTANK", "col": 58, "row": 45, "taken": False, "label": "MISSILE TANK (+5 RAKIET)"},
        {"id": "ETANK_3", "type": "ETANK", "col": 74, "row": 45, "taken": False, "label": "ENERGY TANK (+100 MAX HP)"},
        {"id": "CATARIS_GATE", "type": "GATE", "col": 114, "row": 45, "taken": False, "label": "SEKTOR CATARIS — REAKTOR TERMICZNY!"},
        {"id": "MORPH_BOMBS", "type": "BOMBS", "col": 143, "row": 38, "taken": False, "label": "MORPH BALL BOMBS ([BEAM] W KULCE)"},
        {"id": "SPIDER_MAGNET", "type": "MAGNET", "col": 156, "row": 46, "taken": False, "label": "SPIDER MAGNET (WSPINACZKA PO ŚCIANACH)"},
        {"id": "MTANK_SHAFT", "type": "MTANK", "col": 156, "row": 17, "taken": False, "label": "MISSILE TANK (+5 RAKIET)"},
        {"id": "PHANTOM_CLOAK", "type": "CLOAK", "col": 135, "row": 15, "taken": False, "label": "PHANTOM CLOAK (KAMUFLAŻ AEION)"},
        {"id": "ETANK_4", "type": "ETANK", "col": 173, "row": 14, "taken": False, "label": "ENERGY TANK (+100 MAX HP)"},
        {"id": "MTANK_3", "type": "MTANK", "col": 168, "row": 29, "taken": False, "label": "MISSILE TANK (+10 RAKIET)"},
        {"id": "ITORASH_GATE", "type": "ITORASH_GATE", "col": 175, "row": 52, "taken": False, "label": "SEKTOR 3: ITORASH — TWIERDZA CHOZO!"},
        {"id": "SPEED_BOOSTER", "type": "SPEED", "col": 202, "row": 45, "taken": False, "label": "SPEED BOOSTER (ROZPĘDŹ SIĘ ABY PRZEBIĆ NIEBIESKIE BLOKI!)"},
        {"id": "SUPER_MISSILE", "type": "SUPER", "col": 188, "row": 52, "taken": False, "label": "SUPER MISSILE (RAKIETY ZADAJĄ 2.2X OBRAŻEŃ!)"},
        {"id": "ETANK_5", "type": "ETANK", "col": 239, "row": 52, "taken": False, "label": "ENERGY TANK (+100 MAX HP)"},
        {"id": "PLASMA_BEAM", "type": "PLASMA", "col": 184, "row": 38, "taken": False, "label": "PLASMA BEAM (PRZEBIJA WROGÓW I ZIELONE DRZWI!)"},
        {"id": "MTANK_4", "type": "MTANK", "col": 224, "row": 26, "taken": False, "label": "MISSILE TANK (+15 RAKIET)"},
        {"id": "SCREW_ATTACK", "type": "SCREW", "col": 237, "row": 22, "taken": False, "label": "SCREW ATTACK (DRUGI SKOK NISZCZY WROGÓW!)"},
        {"id": "ETANK_6", "type": "ETANK", "col": 235, "row": 17, "taken": False, "label": "ENERGY TANK (+100 MAX HP)"},
        {"id": "MTANK_5", "type": "MTANK", "col": 193, "row": 15, "taken": False, "label": "MISSILE TANK (+15 RAKIET)"},
        {"id": "FINAL_POD", "type": "VICTORY", "col": 183, "row": 20, "taken": False, "label": "RAVEN BEAK POKONANY — STATKOWIEC GOTOWY DO STARTU!"},
    ]

    save_stations = [
        {"id": 0, "col": 4, "row": 37},
        {"id": 1, "col": 85, "row": 37},
        {"id": 2, "col": 38, "row": 12},
        {"id": 3, "col": 120, "row": 45},
        {"id": 4, "col": 173, "row": 45},
        {"id": 5, "col": 182, "row": 52},
        {"id": 6, "col": 239, "row": 17},
    ]

    return grid, doors, h_doors, pickups, save_stations


def is_solid_tile(state, col, row):
    if col < 0 or col >= MAP_COLS or row < 0 or row >= MAP_ROWS:
        return True
    ch = state["grid"][row][col]
    if ch in ("S", "T", "E", "P", "X", "M", "B", "I"):
        return True
    for d in state["doors"]:
        if not d["open"] and d["col"] == col and d["row"] <= row <= d["row"] + 2:
            return True
    for hd in state["h_doors"]:
        if not hd["open"] and hd["row"] == row and hd["col"] <= col < hd["col"] + hd["w"]:
            return True
    return False


def touching_magnet_wall(state, ent):
    left_c = int((ent["x"] - 3) // TILE)
    right_c = int((ent["x"] + ent["w"] + 2) // TILE)
    top_r = int(ent["y"] // TILE)
    bot_r = int((ent["y"] + ent["h"] - 1) // TILE)
    for r in range(max(0, top_r), min(MAP_ROWS, bot_r + 1)):
        for c in (left_c, right_c):
            if 0 <= c < MAP_COLS and state["grid"][r][c] == "M":
                return True
    return False


def move_entity_grid(state, ent, dx, dy):
    blocked_x = False

    ent["x"] += dx
    left_c = int(ent["x"] // TILE)
    right_c = int((ent["x"] + ent["w"] - 1) // TILE)
    top_r = int(ent["y"] // TILE)
    bot_r = int((ent["y"] + ent["h"] - 1) // TILE)

    for r in range(top_r, bot_r + 1):
        for c in range(left_c, right_c + 1):
            if is_solid_tile(state, c, r):
                if dx > 0:
                    ent["x"] = float(c * TILE - ent["w"])
                elif dx < 0:
                    ent["x"] = float((c + 1) * TILE)
                ent["vx"] = 0.0
                blocked_x = True

    ent["on_ground"] = False
    ent["y"] += dy
    left_c = int(ent["x"] // TILE)
    right_c = int((ent["x"] + ent["w"] - 1) // TILE)
    top_r = int(ent["y"] // TILE)
    bot_r = int((ent["y"] + ent["h"] - 1) // TILE)

    for r in range(top_r, bot_r + 1):
        for c in range(left_c, right_c + 1):
            if is_solid_tile(state, c, r):
                if dy > 0:
                    ent["y"] = float(r * TILE - ent["h"])
                    ent["vy"] = 0.0
                    ent["on_ground"] = True
                elif dy < 0:
                    ent["y"] = float((r + 1) * TILE)
                    ent["vy"] = 0.0

    return blocked_x

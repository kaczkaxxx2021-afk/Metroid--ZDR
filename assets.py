import array
import math
import random
import pygame
from settings import WIDTH, HEIGHT, PAL


def bake_sprite(rows, scale=2, flip_x=False, opaque=False):
    """Tworzy sprite pixel-art skonwertowany natywnie pod ekran (gwarancja 120 FPS)."""
    h = len(rows)
    w = len(rows[0])
    surf = pygame.Surface((w, h), 0 if opaque else pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            col = PAL.get(ch)
            if col is not None:
                surf.set_at((x, y), col)
    if flip_x:
        surf = pygame.transform.flip(surf, True, False)
    if scale != 1:
        surf = pygame.transform.scale(surf, (w * scale, h * scale))
    return surf.convert() if opaque else surf.convert_alpha()


def build_synth_sounds():
    """Generuje lekkie efekty dźwiękowe 8-bit w pamięci (bufor 1024 pod Androida)."""
    sounds = {}
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=1024)

        def make_tone(freq_start, freq_end, duration, volume=0.22, noise=False):
            sr = 22050
            n = int(sr * duration)
            buf = array.array("h")
            phase = 0.0
            for i in range(n):
                t = i / max(1, n)
                freq = freq_start + (freq_end - freq_start) * t
                phase += (2.0 * math.pi * freq) / sr
                env = (1.0 - t) ** 1.4
                val = random.uniform(-1.0, 1.0) if noise else (1.0 if math.sin(phase) >= 0 else -1.0)
                buf.append(int(val * env * volume * 32767))
            return pygame.mixer.Sound(buffer=buf)

        sounds["jump"] = make_tone(260, 620, 0.09, 0.16)
        sounds["double_jump"] = make_tone(420, 880, 0.11, 0.18)
        sounds["screw"] = make_tone(540, 1320, 0.14, 0.20)
        sounds["beam"] = make_tone(920, 340, 0.08, 0.16)
        sounds["plasma"] = make_tone(1180, 480, 0.09, 0.18)
        sounds["charge"] = make_tone(420, 1280, 0.18, 0.24)
        sounds["missile"] = make_tone(540, 140, 0.20, 0.24, noise=True)
        sounds["bomb"] = make_tone(190, 45, 0.26, 0.28, noise=True)
        sounds["parry"] = make_tone(1100, 1750, 0.14, 0.26)
        sounds["pickup"] = make_tone(520, 1040, 0.28, 0.24)
        sounds["hit"] = make_tone(240, 85, 0.14, 0.24, noise=True)
        sounds["boost"] = make_tone(320, 960, 0.22, 0.22)
    except Exception:
        pass
    return sounds


def play_sfx(state, name):
    snd = state["sounds"].get(name)
    if snd is not None:
        try:
            snd.play()
        except Exception:
            pass


def build_pixel_assets():
    """Buduje kompletny zestaw grafik pixel-art przy starcie."""
    assets = {}

    samus_idle = [
        ".....RRRR.......",
        "....RRRRRR......",
        "....RRGGGG......",
        "....RRRRRR......",
        "..OORRRRRROO....",
        ".OOORRRRRROOO...",
        ".ooBBBBBBBBgg...",
        "...BBBBBBBBGGG..",
        "...BBBBBBBBggg..",
        "....BBBBBB......",
        "....RRRRRR......",
        "....BBBBBB......",
        "...BBB..BBB.....",
        "...BBB..BBB.....",
        "..OOO....OOO....",
        "..OOO....OOO....",
        "..oo......oo....",
        "..RR......RR....",
        "..RR......RR....",
        ".RRR......RRR...",
        ".rrr......rrr...",
        "................",
        "................",
        "................",
    ]
    samus_run1 = [
        ".....RRRR.......",
        "....RRRRRR......",
        "....RRGGGG......",
        "....RRRRRR......",
        "..OORRRRRROO....",
        ".OOORRRRRROOO...",
        ".ooBBBBBBBBgg...",
        "...BBBBBBBBGGG..",
        "...BBBBBBBBggg..",
        "....BBBBBB......",
        "....RRRRRR......",
        "...BBBBBBBB.....",
        "..BBB....BBB....",
        ".OOO......OOO...",
        ".oo........oo...",
        "RR..........RR..",
        "RRR........RRR..",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    samus_run2 = [
        ".....RRRR.......",
        "....RRRRRR......",
        "....RRGGGG......",
        "....RRRRRR......",
        "..OORRRRRROO....",
        ".OOORRRRRROOO...",
        ".ooBBBBBBBBgg...",
        "...BBBBBBBBGGG..",
        "...BBBBBBBBggg..",
        "....BBBBBB......",
        "....RRRRRR......",
        "....BBBBBB......",
        "....BB..BB......",
        "...OOO..OOO.....",
        "...oo....oo.....",
        "...RR....RR.....",
        "..RRR....RRR....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    samus_jump = [
        ".....RRRR.......",
        "....RRRRRR......",
        "....RRGGGG......",
        "....RRRRRR......",
        "..OORRRRRROO....",
        ".OOORRRRRROOO...",
        ".ooBBBBBBBBgg...",
        "...BBBBBBBBGGG..",
        "....BBBBBB......",
        "...BBBBBBBB.....",
        "..OOO....OOO....",
        ".RRR......RRR...",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]

    samus_omega = [row.replace("G", "Y").replace("g", "y") for row in samus_idle]
    samus_omega_run = [row.replace("G", "Y").replace("g", "y") for row in samus_run1]

    assets["samus_idle_r"] = bake_sprite(samus_idle, 2, False)
    assets["samus_idle_l"] = bake_sprite(samus_idle, 2, True)
    assets["samus_run1_r"] = bake_sprite(samus_run1, 2, False)
    assets["samus_run1_l"] = bake_sprite(samus_run1, 2, True)
    assets["samus_run2_r"] = bake_sprite(samus_run2, 2, False)
    assets["samus_run2_l"] = bake_sprite(samus_run2, 2, True)
    assets["samus_jump_r"] = bake_sprite(samus_jump, 2, False)
    assets["samus_jump_l"] = bake_sprite(samus_jump, 2, True)
    assets["samus_omega_r"] = bake_sprite(samus_omega, 2, False)
    assets["samus_omega_l"] = bake_sprite(samus_omega, 2, True)
    assets["samus_omega_run_r"] = bake_sprite(samus_omega_run, 2, False)
    assets["samus_omega_run_l"] = bake_sprite(samus_omega_run, 2, True)

    morph_1 = [
        "....RRRR....",
        "..RRRRRRRR..",
        ".RRROOOORRR.",
        ".RROCCCCORR.",
        "RROCC..CCORR",
        "RROC.YY.CORR",
        "RROC.YY.CORR",
        "RROCC..CCORR",
        ".RROCCCCORR.",
        ".RRROOOORRR.",
        "..RRRRRRRR..",
        "....RRRR....",
    ]
    morph_2 = [
        "....RRRR....",
        "..RRRRRRRR..",
        ".RRROOOORRR.",
        ".RROCCCCORR.",
        "RROC.CC.CORR",
        "RROCCYYCCORR",
        "RROCCYYCCORR",
        "RROC.CC.CORR",
        ".RROCCCCORR.",
        ".RRROOOORRR.",
        "..RRRRRRRR..",
        "....RRRR....",
    ]
    assets["morph_1"] = bake_sprite(morph_1, 2)
    assets["morph_2"] = bake_sprite(morph_2, 2)

    for k in list(assets.keys()):
        cloak_copy = assets[k].copy()
        cloak_copy.set_alpha(95)
        assets[f"{k}_cloak"] = cloak_copy

    emmi_1 = [
        ".....WWWWWW.......",
        "....WWWWWWWW......",
        "....WWKKKKWW......",
        "....WWKEEKWW......",
        "....WWWWWWWW......",
        ".....DDDDDD.......",
        "..WWWWWWWWWWWW....",
        ".WWWWDDDDDDWWWW...",
        ".ww..DDDDDD..ww...",
        ".ww..WWDDWW..ww...",
        ".....WWDDWW.......",
        "......DDDD........",
        ".....WW..WW.......",
        "....WW....WW......",
        "...DD......DD.....",
        "..WW........WW....",
        "..WW........WW....",
        ".DD..........DD...",
        ".WW..........WW...",
        "WW............WW..",
        "ww............ww..",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
    ]
    emmi_2 = [
        ".....WWWWWW.......",
        "....WWWWWWWW......",
        "....WWKKKKWW......",
        "....WWKEEKWW......",
        "....WWWWWWWW......",
        ".....DDDDDD.......",
        "..WWWWWWWWWWWW....",
        ".WWWWDDDDDDWWWW...",
        ".ww..DDDDDD..ww...",
        ".ww..WWDDWW..ww...",
        ".....WWDDWW.......",
        "......DDDD........",
        ".....WWWWWW.......",
        ".....WW..WW.......",
        "....DD....DD......",
        "....WW....WW......",
        "...WW......WW.....",
        "...DD......DD.....",
        "..WW........WW....",
        "..ww........ww....",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
    ]
    emmi_green_1 = [row.replace("W", "N").replace("w", "M") for row in emmi_1]
    emmi_green_2 = [row.replace("W", "N").replace("w", "M") for row in emmi_2]
    emmi_yellow_1 = [row.replace("W", "Y").replace("w", "y") for row in emmi_1]
    emmi_yellow_2 = [row.replace("W", "Y").replace("w", "y") for row in emmi_2]

    assets["emmi_1_r"] = bake_sprite(emmi_1, 2, False)
    assets["emmi_1_l"] = bake_sprite(emmi_1, 2, True)
    assets["emmi_2_r"] = bake_sprite(emmi_2, 2, False)
    assets["emmi_2_l"] = bake_sprite(emmi_2, 2, True)
    assets["emmi_g1_r"] = bake_sprite(emmi_green_1, 2, False)
    assets["emmi_g1_l"] = bake_sprite(emmi_green_1, 2, True)
    assets["emmi_g2_r"] = bake_sprite(emmi_green_2, 2, False)
    assets["emmi_g2_l"] = bake_sprite(emmi_green_2, 2, True)
    assets["emmi_y1_r"] = bake_sprite(emmi_yellow_1, 2, False)
    assets["emmi_y1_l"] = bake_sprite(emmi_yellow_1, 2, True)
    assets["emmi_y2_r"] = bake_sprite(emmi_yellow_2, 2, False)
    assets["emmi_y2_l"] = bake_sprite(emmi_yellow_2, 2, True)

    central_unit = [
        "......TTTTTTTTTTTT......",
        "....TTLLLLLLLLLLLLTT....",
        "...TLLDDDDDDDDDDDDLLT...",
        "..TLDDCCCCCCCCCCCCDDLT..",
        ".TLDCCEEEEEEEEEEEECCDLT.",
        ".TLDCERRRRRRRRRRRRECDLT.",
        "TLDCERRYYYYYYYYYYRRECDLT",
        "TLDCERRYYWWWWWWYYRRECDLT",
        "TLDCERRYYWEEEEWYYRRECDLT",
        "TLDCERRYYWEEEEWYYRRECDLT",
        "TLDCERRYYWWWWWWYYRRECDLT",
        "TLDCERRYYYYYYYYYYRRECDLT",
        ".TLDCERRRRRRRRRRRRECDLT.",
        ".TLDCCEEEEEEEEEEEECCDLT.",
        "..TLDDCCCCCCCCCCCCDDLT..",
        "...TLLDDDDDDDDDDDDLLT...",
        "....TTLLLLLLLLLLLLTT....",
        "......TTTTTTTTTTTT......",
        "........TT....TT........",
        ".......TT......TT.......",
        "........................",
        "........................",
        "........................",
        "........................",
    ]
    assets["central_unit"] = bake_sprite(central_unit, 2)

    muzby = [
        "....PPPPPP....",
        "..PPPPPPPPPP..",
        ".PPpPPPPPPpPP.",
        "PPpEEPPPPPEEpP",
        "PPPPPPPPPPPPPP",
        ".pPPPPPPPPPPp.",
        "..pp..pp..pp..",
        ".pp...pp...pp.",
        "pp..........pp",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
    ]
    autsharp = [
        ".....CCCC.....",
        "...CCDDDDCC...",
        "..CDDDDDDDDC..",
        ".CDDEEDDEEDDC.",
        "CDDDDDDDDDDDDC",
        ".CC..CCCC..CC.",
        "CC..........CC",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
    ]
    pyro_bug = [
        "....VVVVVV....",
        "..VVYYYYYYVV..",
        ".VVYEEVVEEYVV.",
        "VVYYYYYYYYYYVV",
        ".vVVYYYYYYVVv.",
        "..vv..vv..vv..",
        ".vv...vv...vv.",
        "vv..........vv",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
    ]
    drone = [
        "....IIIIII....",
        "..IIDDDDDDII..",
        ".IIDCCCCCCBII.",
        "IIDCCEEEECCBII",
        ".IIDCCCCCCBII.",
        "..IIDDDDDDII..",
        "....II..II....",
        "...CC....CC...",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
    ]
    turret = [
        "..TTTTTTTTTT..",
        ".TTDDDDDDDDTT.",
        "TTDDYYYYYYDDTT",
        "TTDYYEEEEYYDTT",
        ".TTDDYYYYDDTT.",
        "..TTTTTTTTTT..",
        "....DDDDDD....",
        "...TTTTTTTT...",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
        "..............",
    ]
    assets["muzby"] = bake_sprite(muzby, 2)
    assets["autsharp"] = bake_sprite(autsharp, 2)
    assets["pyro_bug"] = bake_sprite(pyro_bug, 2)
    assets["drone"] = bake_sprite(drone, 2)
    assets["turret"] = bake_sprite(turret, 2)

    corpius = [
        "........PPPPPPPPPP..........",
        "......PPPPPPPPPPPPPP........",
        ".....PPDDDDDDDDDDDDPP.......",
        "....PPDDPPPPPPPPPPDDPP......",
        "...PPDDPPPEEEEEEPPPDDPP.....",
        "..PPDDPPPEEYYYYEEPPPDDPP....",
        "..PPDDPPPEEYKKYEEPPPDDPP....",
        "..PPDDPPPEEYYYYEEPPPDDPP....",
        "...PPDDPPPEEEEEEPPPDDPP.....",
        "....PPDDDDDDDDDDDDDDPP......",
        "..PPPPPPPPPPPPPPPPPPPPPP....",
        ".PPpPPPPPPPPPPPPPPPPPPpPP...",
        "PPpPP..PPPPPPPPPPPP..PPpPP..",
        "PPpP....PPPPPPPPPP....PpPP..",
        ".pp......PPPPPPPP......pp...",
        "..........PP..PP............",
        ".........PP....PP...........",
        "........PP......PP..........",
        ".......pp........pp.........",
        "............................",
        "............................",
        "............................",
        "............................",
        "............................",
        "............................",
        "............................",
        "............................",
        "............................",
    ]
    assets["corpius_l"] = bake_sprite(corpius, 3, False)
    assets["corpius_r"] = bake_sprite(corpius, 3, True)

    kraid = [
        "........MMMMMMMMMMMM............",
        "......MMMMMMMMMMMMMMMM..........",
        ".....MMDDDDDDDDDDDDDDMM.........",
        "....MMDDRRRRRRRRRRRRBDMM........",
        "...MMDDRRREEEEEEERRRRBDMM.......",
        "..MMDDRRREEYYYYEEERRRRBDMM......",
        "..MMDDRRREEYKKYEEERRRRBDMM......",
        "...MMDDRRRRRRRRRRRRRRBDMM.......",
        "....MMDDDDWWWWWWWWDDDDMM........",
        "...MMMMMMMMMMMMMMMMMMMMMM.......",
        "..MMMMMMMMYYYYYYYYMMMMMMMM......",
        ".MMMMMMMYYYYYYYYYYYYMMMMMMM.....",
        "MMMMMMMYYYYVVVVVVYYYYMMMMMMM....",
        "MMMMMMYYYYVVVVVVVVYYYYMMMMMM....",
        "MMMMMMYYYYVVVVVVVVYYYYMMMMMM....",
        ".MMMMMMYYYYVVVVVVYYYYMMMMMM.....",
        "..MMMMMMYYYYYYYYYYYYMMMMMM......",
        "...MMMMMMYYYYYYYYYYMMMMMM.......",
        "....MMMMM..MMMMMM..MMMMM........",
        "...MMMMM....MMMM....MMMMM.......",
        "..MMMMM......MM......MMMMM......",
        ".MMMMM................MMMMM.....",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
    ]
    assets["kraid_l"] = bake_sprite(kraid, 4, False)
    assets["kraid_r"] = bake_sprite(kraid, 4, True)

    chozo_soldier = [
        "......RRRRRR..........",
        ".....RRRRRRRR.........",
        ".....RRCCCCRR.........",
        ".....RRRRRRRR.........",
        "...IIIIIIIIIIII.......",
        "..IIIIIIIIIIIIII......",
        ".CC..DDDDDDDD..II.....",
        "CC...DDDDDDDD...II....",
        "CC...IIIIIIII...II....",
        "CC...IIIIIIII...II....",
        ".CC..DDDDDDDD..II.....",
        ".....III..III.........",
        "....III....III........",
        "...DDD......DDD.......",
        "..III........III......",
        ".III..........III.....",
        "......................",
        "......................",
        "......................",
        "......................",
        "......................",
        "......................",
    ]
    assets["chozo_soldier_l"] = bake_sprite(chozo_soldier, 3, False)
    assets["chozo_soldier_r"] = bake_sprite(chozo_soldier, 3, True)

    raven_beak = [
        "........IIIIIIII..........",
        ".......IIIIIIIIII.........",
        ".......IIEEIIEEII.........",
        ".......IIIIIIIIII.........",
        "..YYYYIIIIIIIIIIIIYYYY....",
        ".YYYYYYIIIIIIIIIIYYYYYY...",
        "YYYY..IIIIIIIIIIII..YYYY..",
        "YYY...IIDDDDDDDDII...YYY..",
        "YY....IIYYYYYYYYII....YY..",
        "......IIYYYYYYYYII........",
        "......IIDDDDDDDDII........",
        ".....IIII......IIII.......",
        "....IIII........IIII......",
        "...DDDD..........DDDD.....",
        "..IIII............IIII....",
        ".IIII..............IIII...",
        "..........................",
        "..........................",
        "..........................",
        "..........................",
        "..........................",
        "..........................",
        "..........................",
        "..........................",
    ]
    assets["raven_beak_l"] = bake_sprite(raven_beak, 4, False)
    assets["raven_beak_r"] = bake_sprite(raven_beak, 4, True)

    tile_rock = [
        "HHHHHHHHHHHHHHHH",
        "HMMMMSSSSSSMMMMH",
        "HSSSHHSSSSHHSSSH",
        "SSSSSHSSSSSHSSSS",
        "SSsSSSSSSSSSSsSS",
        "SSssSSSSSSSSssSS",
        "SSSSSSSHHSSSSSSS",
        "SSSSSSSHHSSSSSSS",
        "SSsSSSSSSSSSSsSS",
        "SSSSSSsSSsSSSSSS",
        "SSSSSssSSssSSSSS",
        "SSSHHSSSSSSSSHHH",
        "SSSHHSSSSSSSSHHH",
        "SSSSSSSSsSSSSSSS",
        "SSSSSSSSssSSSSSS",
        "ssssssssssssssss",
    ]
    tile_tech = [
        "CCCCCCCCCCCCCCCC",
        "TTTTTTTTTTTTTTTT",
        "TttTTTTTTTTTTttT",
        "Tt..TTTTTTTT..tT",
        "TTTTTTtTTtTTTTTT",
        "TTTTTTtTTtTTTTTT",
        "TTTTTTTTTTTTTTTT",
        "tttttttttttttttt",
        "TTTTTTTTTTTTTTTT",
        "TTTTTTtTTtTTTTTT",
        "TTTTTTtTTtTTTTTT",
        "Tt..TTTTTTTT..tT",
        "TttTTTTTTTTTTttT",
        "TTTTTTTTTTTTTTTT",
        "tttttttttttttttt",
        "KKKKKKKKKKKKKKKK",
    ]
    tile_emmi = [
        "LLLLLLLLLLLLLLLL",
        "LllLLLLLLLLLLllL",
        "LlCCCCCCCCCCCCll",
        "LlCllllllllllCll",
        "LlClLLLLLLLLlCll",
        "LlClLLLLLLLLlCll",
        "LlClLLlLLlLLlCll",
        "LlClLLlLLlLLlCll",
        "LlClLLLLLLLLlCll",
        "LlClLLLLLLLLlCll",
        "LlCllllllllllCll",
        "LlCCCCCCCCCCCCll",
        "LllLLLLLLLLLLllL",
        "llllllllllllllll",
        "DDDDDDDDDDDDDDDD",
        "KKKKKKKKKKKKKKKK",
    ]
    tile_lava = [
        "VVVVYYVVVVYYVVVV",
        "VYYVVVVVVVVVVYYV",
        "VVVVVVvVVvVVVVVV",
        "VVVVVvvVVvvVVVVV",
        "vVVVVVVVVVVVVVVv",
        "vvVVVVVYYVVVVVvv",
        "VVVVVVYYYYVVVVVV",
        "VVvVVVVYYVVVVvVV",
        "VvvVVVVVVVVVVvvV",
        "VVVVVVVVVVVVVVVV",
        "vvVVVVvVVvVVVVvv",
        "VVVVVvvVVvvVVVVV",
        "VVVVVVVVVVVVVVVV",
        "vVVVVVVVVVVVVVVv",
        "vvVVVVVVVVVVVVvv",
        "vvvvvvvvvvvvvvvv",
    ]
    tile_tunnel = [
        "PPPPPPPPPPPPPPPP",
        "pTTTTTTTTTTTTTTp",
        "pTttttttttttttTp",
        "pTtPPPPPPPPPPtTp",
        "pTtp........ptTp",
        "pTtp........ptTp",
        "pTtPPPPPPPPPPtTp",
        "pTttttttttttttTp",
        "pTTTTTTTTTTTTTTp",
        "PPPPPPPPPPPPPPPP",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    tile_bomb = [
        "YYYYYYYYYYYYYYYY",
        "YOOYYYYYYYYYYOOY",
        "YOY..YYYYYY..YOY",
        "YYY..YYYYYY..YYY",
        "YYYYYY....YYYYYY",
        "YYYYYY....YYYYYY",
        "YYY..YYYYYY..YYY",
        "YOY..YYYYYY..YOY",
        "YOOYYYYYYYYYYOOY",
        "YYYYYY....YYYYYY",
        "YYYYYY....YYYYYY",
        "YYY..YYYYYY..YYY",
        "YOY..YYYYYY..YOY",
        "YOOYYYYYYYYYYOOY",
        "YYYYYYYYYYYYYYYY",
        "oooooooooooooooo",
    ]
    tile_magnet = [
        "CCCCCCCCCCCCCCCC",
        "CBBBBBBBBBBBBBBC",
        "CBCCCCCCCCCCCCBC",
        "CBCBBBBBBBBBBCBC",
        "CBCBCCCCCCCCBCBC",
        "CBCBCBBBBBBCBCBC",
        "CBCBCBCCCCBCBCBC",
        "CBCBCBCBBBCBCBCB",
        "CBCBCBCBBBCBCBCB",
        "CBCBCBCCCCBCBCBC",
        "CBCBCBBBBBBCBCBC",
        "CBCBCCCCCCCCBCBC",
        "CBCBBBBBBBBBBCBC",
        "CBCCCCCCCCCCCCBC",
        "CBBBBBBBBBBBBBBC",
        "CCCCCCCCCCCCCCCC",
    ]
    tile_speed = [
        "BBBBBBBBBBBBBBBB",
        "BCCCCCCCCCCCCCCB",
        "BC..BBBBBBBB..CB",
        "BCB..BBBBBB..BCB",
        "BCBB..BBBB..BBCB",
        "BCBBB..BB..BBBCB",
        "BCBBBB....BBBBCB",
        "BCBBBB....BBBBCB",
        "BCBBB..BB..BBBCB",
        "BCBB..BBBB..BBCB",
        "BCB..BBBBBB..BCB",
        "BC..BBBBBBBB..CB",
        "BCCCCCCCCCCCCCCB",
        "BBBBBBBBBBBBBBBB",
        "bbbbbbbbbbbbbbbb",
        "KKKKKKKKKKKKKKKK",
    ]
    tile_itorash = [
        "YYYYYYYYYYYYYYYY",
        "YIIIIIIIIIIIIIIY",
        "YIiIIIIIIIIIIiIY",
        "YIiCCCCCCCCCCiIY",
        "YIiCiiiiiiiiCiIY",
        "YIiCiIIIIIIiCiIY",
        "YIiCiIIIIIIiCiIY",
        "YIiCiiiiiiiiCiIY",
        "YIiCCCCCCCCCCiIY",
        "YIiIIIIIIIIIIiIY",
        "YIIIIIIIIIIIIIIY",
        "iiiiiiiiiiiiiiii",
        "TTTTTTTTTTTTTTTT",
        "tttttttttttttttt",
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKKKKKKKKKK",
    ]

    assets["tile_rock"] = bake_sprite(tile_rock, 2, opaque=True)
    assets["tile_tech"] = bake_sprite(tile_tech, 2, opaque=True)
    assets["tile_emmi"] = bake_sprite(tile_emmi, 2, opaque=True)
    assets["tile_lava"] = bake_sprite(tile_lava, 2, opaque=True)
    assets["tile_tunnel"] = bake_sprite(tile_tunnel, 2, opaque=False)
    assets["tile_bomb"] = bake_sprite(tile_bomb, 2, opaque=True)
    assets["tile_magnet"] = bake_sprite(tile_magnet, 2, opaque=True)
    assets["tile_speed"] = bake_sprite(tile_speed, 2, opaque=True)
    assets["tile_itorash"] = bake_sprite(tile_itorash, 2, opaque=True)

    pickup_etank = [
        "....CCCCCCCC....",
        "..CCWWWWWWWWCC..",
        ".CWCCCCCCCCCCWC.",
        "CWCCGGGGGGGGCCWC",
        "CWCGWWWWWWWWGCWC",
        "CWCGWGGGGGGWGCWC",
        "CWCGWGWWWWGWGCWC",
        "CWCGWGWWWWGWGCWC",
        "CWCGWGGGGGGWGCWC",
        "CWCGWWWWWWWWGCWC",
        "CWCCGGGGGGGGCCWC",
        ".CWCCCCCCCCCCWC.",
        "..CCWWWWWWWWCC..",
        "....CCCCCCCC....",
        "................",
        "................",
    ]
    pickup_missile = [
        "......RRRR......",
        ".....RRRRRR.....",
        "....RRYYYYRR....",
        "....RRYYYYRR....",
        "...RRRRRRRRRR...",
        "...RRWWWWWRRR...",
        "...RRRRRRRRRR...",
        "..RRRRRRRRRRRR..",
        "..RR..RRRR..RR..",
        ".RR...RRRR...RR.",
        "RR....RRRR....RR",
        "......YYYY......",
        ".....YYYYYY.....",
        "................",
        "................",
        "................",
    ]
    pickup_ability = [
        ".....YYYYYY.....",
        "...YYWWWWWWYY...",
        "..YWCCCCCCCCWY..",
        ".YWCCPPPPPPCCWY.",
        ".YWCPWWWWWWPCWY.",
        "YWCPWPPPPPPWPCWY",
        "YWCPWPYYYYPWPCWY",
        "YWCPWPYYYYPWPCWY",
        "YWCPWPPPPPPWPCWY",
        ".YWCPWWWWWWPCWY.",
        ".YWCCPPPPPPCCWY.",
        "..YWCCCCCCCCWY..",
        "...YYWWWWWWYY...",
        ".....YYYYYY.....",
        "................",
        "................",
    ]
    station_pad = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "....CCCCCCCC....",
        "..CCGGGGGGGGCC..",
        ".CGGGGGGGGGGGGC.",
        "TTTTTTTTTTTTTTTT",
        "TttTTTTTTTTTTttT",
        "KKKKKKKKKKKKKKKK",
    ]
    assets["pickup_etank"] = bake_sprite(pickup_etank, 2)
    assets["pickup_missile"] = bake_sprite(pickup_missile, 2)
    assets["pickup_ability"] = bake_sprite(pickup_ability, 2)
    assets["station_pad"] = bake_sprite(station_pad, 2)

    dark_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    dark_overlay.fill((4, 8, 16, 224))
    assets["dark_overlay"] = dark_overlay.convert_alpha()

    return assets

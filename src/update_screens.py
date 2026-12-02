import random
import math
import json
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError

from get_fortnite_data import get_fortnite_data
from get_overwatch_data import get_overwatch_data
from text_renderer import overlay_text_on_gif
from convert_image import convert_image
from image_overlay import overlay_gifs

FORTNITE_USERNAME = "likej3nnie"

OVERWATCH_ID = "fe57a78fb97495a3e0f53aa1d206a1%7Cd220fce4c687e2bb9c932a4f964ff0ec"
PLATFORM = "console"         # pc or console
GAMEMODE = "competitive"     # competitive or quickplay

# open text overlay file
with open("assets/data/text_overlays.json", "r") as file:
    text_overlays = json.load(file)

def add_stat_to_overlay(overlay_key, index, fortnite_player):
    key, value = list(text_overlays[overlay_key].items())[index]
    if key == 'timePlayed':
        days = math.floor(fortnite_player['timePlayed'] / (60 * 24))
        hours = math.floor((fortnite_player['timePlayed'] / 60) % 24)
        value[0]['text'] = f"{days}" + value[0]['text']
        value[1]['text'] = f"{hours}" + value[1]['text']
    else:
        value[1]['text'] = f"{fortnite_player[key]}" + value[1]['text']
    return value

def set_random_map(overwatch_player):
    while len(overwatch_player['maps']) > 0:
        try:
            input = {
                "source": overwatch_player['maps'][-1],
                "is_url": True,
                "name": f"overwatch/rand_map",
                "x_offset": 0,
                "y_offset": 0,
                "brightness": 0.75
            }
            convert_image(**input)
            overwatch_player['maps'].pop()
            return 
        except (HTTPError, URLError, OSError) as e:
            print(f"Skipping invalid image: {input['source']} ({e})")
            overwatch_player['maps'].pop()


def update_screens():

    # ==================================================
    # FORTNITE
    # ==================================================
    fortnite_player = get_fortnite_data(FORTNITE_USERNAME)

    # stats
    ind1, ind2 = random.sample(range(0, len(text_overlays['jonesy.gif']) - 1), 2)

    overlay_text_on_gif(
        "assets/images/fortnite/jonesy.gif",
        "screens/fortnite_jonesy.gif",
        add_stat_to_overlay('jonesy.gif', ind1, fortnite_player)
    )

    overlay_text_on_gif(
        "assets/images/fortnite/lisa.gif",
        "screens/fortnite_lisa.gif",
        add_stat_to_overlay('lisa.gif', ind2, fortnite_player)
    )

    # map
    input = {
        "source": fortnite_player['mapURL'],
        "is_url": True,
        "name": "fortnite/map",
        "x_offset": 0,
        "y_offset": 100,
    }
    convert_image(**input)

    start = datetime.fromisoformat(fortnite_player['seasonStart']).strftime('%d/%m')
    end = datetime.fromisoformat(fortnite_player['seasonEnd']).strftime('%d/%m')

    text_overlays['map.gif'][0]['text'] = f"SEASON: {fortnite_player['seasonNum']}"
    text_overlays['map.gif'][1]['text'] = f"{start}-{end}"
    overlay_text_on_gif(
        "assets/images/fortnite/map.gif",
        "screens/fortnite_map.gif",
        text_overlays['map.gif']
    )

    # item shop
    input = {
        "source": fortnite_player['skinData']['image'],
        "is_url": True,
        "name": "fortnite/shop_skin_icon",
        "x_offset": 0,
        "y_offset": 0,
        "width": 30,
        "height": 30,
        "remove_background": True
    }
    convert_image(**input)

    rarity_background_file_path = f"assets/images/fortnite/backgrounds/{fortnite_player['skinData']['rarity']}_fortnite_background.gif"
    if not Path(rarity_background_file_path).is_file():
        rarity_background_file_path = "assets/images/fortnite/backgrounds/fortnite_background.gif"

    overlay_gifs(
        background_gif=rarity_background_file_path,
        overlays=[
            {'path': "assets/images/fortnite/shop_skin_icon.gif", 'position': (34, 2)}
        ],
        output_gif="assets/images/fortnite/shop_skin.gif",
    )

    text_overlays['shop_skin.gif'][0]['text'] = fortnite_player['skinData']['name'].replace(" ", "-")
    overlay_text_on_gif(
        "assets/images/fortnite/shop_skin.gif",
        "screens/fortnite_shop_skin.gif",
        text_overlays['shop_skin.gif']
    )


    # ==================================================
    # OVERWATCH
    # ==================================================
    overwatch_player = get_overwatch_data(OVERWATCH_ID, PLATFORM, GAMEMODE)

    # namecard background
    if overwatch_player['namecard'] != None:
        alignments = [-400, 0, 400]
        input = {
            "source": overwatch_player['namecard'],
            "is_url": True,
            "name": "overwatch/namecard",
            "x_offset": alignments[random.randint(0, len(alignments) - 1)],
            "y_offset": 0
        }
        convert_image(**input)

    # title
    text_overlays['namecard.gif'][0]['text'] = overwatch_player['title']
    overlay_text_on_gif(
        "assets/images/overwatch/namecard.gif",
        "screens/overwatch_tagline.gif",
        text_overlays['namecard.gif']
    )

    # ranks
    ranks = [['tank', overwatch_player['tank']], ["damage", overwatch_player['damage']], ['support', overwatch_player['support']]]
    for i in range(len(ranks)):
        input = {
            "source": ranks[i][1]['rank_icon'],
            "is_url": True,
            "name": f"overwatch/ranks/{ranks[i][0]}_rank_icon",
            "x_offset": 0,
            "y_offset": 0,
            "width": 18,
            "height": 20,
            "transparent_color": (0, 0, 0),
            "color_tolerance": 25
        }
        convert_image(**input)

        text_overlays['rank_background.gif'][i]['text'] = ranks[i][1]['tier']
        if ranks[i][1]['tier'] == 1:
            text_overlays['rank_background.gif'][i]['x'] += 1

    overlay_gifs(
        background_gif="assets/images/overwatch/ranks/rank_background.gif",
        overlays=[
            {"path": "assets/images/overwatch/ranks/tank_rank_icon.gif", "position": (1, 11)},
            {"path": "assets/images/overwatch/ranks/damage_rank_icon.gif", "position": (23, 11)},
            {"path": "assets/images/overwatch/ranks/support_rank_icon.gif", "position": (45, 11)}
        ],
        output_gif="assets/images/overwatch/ranks/rank_background_with_ranks.gif",
    )
    
    overlay_text_on_gif(
        "assets/images/overwatch/ranks/rank_background_with_ranks.gif",
        "screens/overwatch_rank.gif",
        text_overlays['rank_background.gif']
    )
    

    # rankings
    hero_rankings = [
        ["TOP-KD", overwatch_player['hero_comp_kd']], 
        ["HRS-PLAYED", overwatch_player['hero_comp_time_played']], 
        ["TOP-WINS", overwatch_player['hero_comp_games_won']], 
        ["TOP-WIN%", overwatch_player['hero_comp_win_percentage']], 
        ["KILL STREAK", overwatch_player['hero_comp_kill_streak']]
    ]
    hero_ranking = hero_rankings[random.randint(0, len(hero_rankings) - 1)]
    
    for hero in hero_ranking[1][:3]:
        input = {
            "source": overwatch_player['heroes'][hero['hero']],
            "is_url": True,
            "name": f"overwatch/heroes/{hero['hero']}",
            "x_offset": 0,
            "y_offset": 0,
            "width": 18,
            "height": 18,
        }
        convert_image(**input)
    
    overlay_gifs(
        background_gif="assets/images/transparent_background.gif",
        overlays=[
            {"path": f"assets/images/overwatch/heroes/{hero_ranking[1][0]['hero']}.gif", "position": (2, 7)},
            {"path": f"assets/images/overwatch/heroes/{hero_ranking[1][1]['hero']}.gif", "position": (23, 7)},
            {"path": f"assets/images/overwatch/heroes/{hero_ranking[1][2]['hero']}.gif", "position": (44, 7)}
        ],
        output_gif="assets/images/overwatch/heroes/hero_ranking.gif",
    )

    text_overlays['hero_ranking.gif'][0]['text'] = hero_ranking[0]
    text_overlays['hero_ranking.gif'][1]['text'] = hero_ranking[1][0]['value']
    text_overlays['hero_ranking.gif'][2]['text'] = hero_ranking[1][1]['value']
    text_overlays['hero_ranking.gif'][3]['text'] = hero_ranking[1][2]['value']
        
    overlay_text_on_gif(
        "assets/images/overwatch/heroes/hero_ranking.gif",
        "screens/overwatch_hero_ranking.gif",
        text_overlays['hero_ranking.gif']
    )

    #hero profiles 
    set_random_map(overwatch_player)

    hero_categories = ['hero_comp_time_played', 'hero_comp_games_won', 'hero_comp_kd']
    rand_hero_ind = random.randint(0, len(overwatch_player['hero_comp_time_played']) - 1)
    rand_hero_name = overwatch_player['hero_comp_time_played'][rand_hero_ind]['hero']
    rand_hero_stats = {category: overwatch_player[category][rand_hero_ind]['value'] for category in hero_categories}

    input = {
        "source": overwatch_player['heroes'][rand_hero_name],
        "is_url": True,
        "name": f"overwatch/heroes/{rand_hero_name}",
        "x_offset": 0,
        "y_offset": 0,
        "width": 22,
        "height": 22
    }
    convert_image(**input)

    overlay_gifs(
        background_gif="assets/images/overwatch/rand_map.gif",
        overlays=[
            {"path": f"assets/images/overwatch/heroes/{rand_hero_name}.gif", "position": (2, 8)},
        ],
        output_gif="assets/images/overwatch/heroes/hero_stats.gif",
    )

    text_overlays['hero_stats.gif'][0]['text'] = f"{text_overlays['hero_stats.gif'][0]['text']}{rand_hero_stats['hero_comp_kd']}"
    text_overlays['hero_stats.gif'][1]['text'] = f"{text_overlays['hero_stats.gif'][1]['text']}{rand_hero_stats['hero_comp_games_won']}"
    text_overlays['hero_stats.gif'][2]['text'] = f"{text_overlays['hero_stats.gif'][2]['text']}{rand_hero_stats['hero_comp_time_played']}"
    text_overlays['hero_stats.gif'][3]['text'] = rand_hero_name.upper()
    overlay_text_on_gif(
        "assets/images/overwatch/heroes/hero_stats.gif",
        "screens/overwatch_hero_stats.gif",
        text_overlays['hero_stats.gif']
    )

    # season
    set_random_map(overwatch_player)

    text_overlays['overwatch_map.gif'][0]['text'] = f"SEASON: {overwatch_player['season']}"
    overlay_text_on_gif(
        "assets/images/overwatch/rand_map.gif",
        "screens/overwatch_map.gif",
        text_overlays['overwatch_map.gif']
    )

    # stats
    stats = [
        ['PROT./SAVES', f"{overwatch_player['protects']}/{overwatch_player['saves']}"],
        ['GAME-HIGH', f"KILLS: {overwatch_player['most_kills']}"],
        ['GAME-HIGH', f"DMG: {overwatch_player['most_damage']}"],
        ['GAME-HIGH', f"HEALS: {overwatch_player['most_healing']}"],
        ['KILLSTREAK', f"{overwatch_player['most_killstreak']} KILLS"],
        ['GAME-HIGH', f"AST: {overwatch_player['most_assists']}"],
        ['WINS/GAMES', f"{overwatch_player['total_games_won']}/{overwatch_player['total_games_played']}"],
        ['K/D', f"{overwatch_player['total_kills']} / {overwatch_player['total_deaths']}"],
        ['MULTIKILLS', overwatch_player['total_multikills']],
        ['TOTAL', f"{round(overwatch_player['total_time_played'] / 3600, 2)} HOURS"],
    ]

    right_sprites = [
        ['sprite1.gif', -3, 0],
        ['sprite2.gif', -10, 2],
    ]

    left_sprites = [
        ['sprite3.gif', 0, 5],
        ['sprite4.gif', 28, 5],
        ['sprite5.gif', 10, 5],
        ['sprite6.gif', 10, -8],
    ]

    stats = list(zip(random.sample(stats, 3), random.sample(left_sprites, 2) + random.sample(right_sprites, 1)))

    for i in range(3):
        set_random_map(overwatch_player)

        stat_num = i + 1
        overlay_gifs(
            background_gif=f"assets/images/overwatch/rand_map.gif",
            overlays=[
                {"path": f"assets/images/overwatch/{stats[i][1][0]}", "position": (stats[i][1][1] ,stats[i][1][2])},
            ],
            output_gif=f"assets/images/overwatch/stats{stat_num}.gif",
        )

        text_overlays[f'overwatch_stat_{stat_num}'][0]['text'] = stats[i][0][0]
        text_overlays[f'overwatch_stat_{stat_num}'][1]['text'] = stats[i][0][1]
        overlay_text_on_gif(
            f"assets/images/overwatch/stats{stat_num}.gif",
            f"screens/overwatch_stat_{stat_num}.gif",
            text_overlays[f'overwatch_stat_{stat_num}']
        )

if __name__ == "__main__":
    update_screens()
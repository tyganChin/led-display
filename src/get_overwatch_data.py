import requests
import random

BASE_URL = "https://overfast-api.tekrop.fr"

def format_hours(seconds):
    hours = seconds / 3600

    if hours >= 100:
        return f"{hours:.0f}"
    elif hours >= 10:
        return f"{hours:.1f}"
    else:
        return f"{hours:.2f}"

def get_overwatch_data(player_id, platform, gamemode):
    overwatch_data = {}

    url = f"{BASE_URL}/players/{player_id}"

    params = {
        "platform": platform,
        "gamemode": gamemode
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    
    overwatch_data['username'] = data['summary']['username']
    overwatch_data['avatar'] = data['summary']['avatar']
    overwatch_data['namecard'] = data['summary']['namecard']
    overwatch_data['title'] = data['summary']['title']
    overwatch_data['endorsement'] = data['summary']['endorsement']['frame']

    overwatch_data['season'] = data['summary']['competitive']['console']['season']
    overwatch_data['tank'] = data['summary']['competitive']['console']['tank']
    overwatch_data['damage'] = data['summary']['competitive']['console']['damage']
    overwatch_data['support'] = data['summary']['competitive']['console']['support']

    hero_comp = data['stats']['console']['competitive']['heroes_comparisons']
    overwatch_data['hero_comp_time_played'] = [{'hero': hero['hero'], 'value': format_hours(hero['value'])} for hero in hero_comp['time_played']['values']]
    overwatch_data['hero_comp_games_won'] = hero_comp['games_won']['values']
    overwatch_data['hero_comp_win_percentage'] = [{'hero': hero['hero'], 'value': f"{hero['value']}%"} for hero in hero_comp['win_percentage']['values']]
    overwatch_data['hero_comp_kd'] = hero_comp['eliminations_per_life']['values']
    overwatch_data['hero_comp_kill_streak'] = hero_comp['kill_streak_best']['values']
    overwatch_data['hero_comp_multikill'] = hero_comp['multikill_best']['values']

    career = data['stats']['console']['competitive']['career_stats']['all-heroes']
    overwatch_data['protects'] = career[0]['stats'][0]['value']
    overwatch_data['saves'] = career[0]['stats'][1]['value']
    overwatch_data['most_kills'] = career[1]['stats'][0]['value']
    overwatch_data['most_damage'] = career[1]['stats'][2]['value']
    overwatch_data['most_healing'] = career[1]['stats'][3]['value']
    overwatch_data['most_multikill'] = career[1]['stats'][8]['value']
    overwatch_data['most_killstreak'] = career[1]['stats'][13]['value']
    overwatch_data['most_assists'] = career[1]['stats'][16]['value']

    overwatch_data['total_time_played'] = career[3]['stats'][0]['value']
    overwatch_data['total_games_played'] = career[3]['stats'][1]['value']
    overwatch_data['total_games_won'] = career[3]['stats'][2]['value']
    overwatch_data['total_games_lost'] = career[3]['stats'][3]['value']

    overwatch_data['total_damage_done'] = career[4]['stats'][2]['value']
    overwatch_data['total_deaths'] = career[4]['stats'][4]['value']
    overwatch_data['total_kills'] = career[4]['stats'][5]['value']
    overwatch_data['total_multikills'] = career[4]['stats'][12]['value']

    overwatch_data['total_assists'] = career[5]['stats'][2]['value']
    overwatch_data['total_healing'] = career[5]['stats'][3]['value']

    # hero pictures
    response = requests.get('https://overfast-api.tekrop.fr/heroes', timeout=30)
    response.raise_for_status()
    data = response.json()
    overwatch_data['heroes'] = {hero["key"]: hero["portrait"] for hero in data}
    
    # map pictures
    response = requests.get('https://overfast-api.tekrop.fr/maps', timeout=30)
    response.raise_for_status()
    data = response.json()
    overwatch_data['maps'] = random.sample([map['screenshot'] for map in data], len(data))

    return overwatch_data

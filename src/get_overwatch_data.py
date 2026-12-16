import requests
import random

BASE_URL = "https://overfast-api.tekrop.fr"

def safe_get(data, *keys):
    try:
        for key in keys:
            data = data[key]
            if data is None:
                return None
        return data
    except (KeyError, IndexError, TypeError):
        return None


def format_hours(seconds):
    if seconds is None:
        return None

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

    # Player summary
    overwatch_data['username'] = safe_get(data, 'summary', 'username')
    overwatch_data['avatar'] = safe_get(data, 'summary', 'avatar')
    overwatch_data['namecard'] = safe_get(data, 'summary', 'namecard')
    overwatch_data['title'] = safe_get(data, 'summary', 'title')
    overwatch_data['endorsement'] = safe_get(data, 'summary', 'endorsement', 'frame')

    # Competitive ranks
    overwatch_data['season'] = safe_get(data, 'summary', 'competitive', 'console', 'season')
    overwatch_data['tank'] = safe_get(data, 'summary', 'competitive', 'console', 'tank')
    overwatch_data['damage'] = safe_get(data, 'summary', 'competitive', 'console', 'damage')
    overwatch_data['support'] = safe_get(data, 'summary', 'competitive', 'console', 'support')

    # Hero comparisons
    hero_comp = safe_get(data, 'stats', 'console', 'competitive', 'heroes_comparisons')

    time_played = safe_get(hero_comp, 'time_played', 'values') or []
    games_won = safe_get(hero_comp, 'games_won', 'values')
    win_percentage = safe_get(hero_comp, 'win_percentage', 'values')
    eliminations_per_life = safe_get(hero_comp, 'eliminations_per_life', 'values')
    kill_streak = safe_get(hero_comp, 'kill_streak_best', 'values')

    overwatch_data['hero_comp_time_played'] = [
        {
            'hero': safe_get(hero, 'hero'),
            'value': format_hours(safe_get(hero, 'value'))
        }
        for hero in time_played
    ] if time_played else None

    overwatch_data['hero_comp_games_won'] = games_won

    overwatch_data['hero_comp_win_percentage'] = [
        {
            'hero': safe_get(hero, 'hero'),
            'value': f"{hero['value']}%" if safe_get(hero, 'value') is not None else None
        }
        for hero in win_percentage
    ] if win_percentage else None

    overwatch_data['hero_comp_kd'] = eliminations_per_life
    overwatch_data['hero_comp_kill_streak'] = kill_streak

    # Career stats
    career = safe_get(data, 'stats', 'console', 'competitive', 'career_stats', 'all-heroes')

    overwatch_data['protects'] = safe_get(career, 0, 'stats', 0, 'value')
    overwatch_data['saves'] = safe_get(career, 0, 'stats', 1, 'value')
    overwatch_data['most_kills'] = safe_get(career, 1, 'stats', 0, 'value')
    overwatch_data['most_damage'] = safe_get(career, 1, 'stats', 2, 'value')
    overwatch_data['most_healing'] = safe_get(career, 1, 'stats', 3, 'value')
    overwatch_data['most_multikill'] = safe_get(career, 1, 'stats', 8, 'value')
    overwatch_data['most_killstreak'] = safe_get(career, 1, 'stats', 13, 'value')
    overwatch_data['most_assists'] = safe_get(career, 1, 'stats', 16, 'value')

    overwatch_data['total_time_played'] = safe_get(career, 3, 'stats', 0, 'value')
    overwatch_data['total_games_played'] = safe_get(career, 3, 'stats', 1, 'value')
    overwatch_data['total_games_won'] = safe_get(career, 3, 'stats', 2, 'value')
    overwatch_data['total_games_lost'] = safe_get(career, 3, 'stats', 3, 'value')

    overwatch_data['total_damage_done'] = safe_get(career, 4, 'stats', 2, 'value')
    overwatch_data['total_deaths'] = safe_get(career, 4, 'stats', 4, 'value')
    overwatch_data['total_kills'] = safe_get(career, 4, 'stats', 5, 'value')
    overwatch_data['total_multikills'] = safe_get(career, 4, 'stats', 12, 'value')

    overwatch_data['total_assists'] = safe_get(career, 5, 'stats', 2, 'value')
    overwatch_data['total_healing'] = safe_get(career, 5, 'stats', 3, 'value')

    # Hero pictures
    response = requests.get(f'{BASE_URL}/heroes', timeout=30)
    response.raise_for_status()
    data = response.json()

    overwatch_data['heroes'] = {
        hero["key"]: hero["portrait"]
        for hero in data
    }

    # Map pictures
    response = requests.get(f'{BASE_URL}/maps', timeout=30)
    response.raise_for_status()
    data = response.json()

    overwatch_data['maps'] = random.sample(
        [map['screenshot'] for map in data],
        len(data)
    )

    return overwatch_data

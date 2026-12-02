import requests
import random

from config import get_secret

def get_fortnite_data(username): 
    data = {}

    FORTNITE_API_KEY = get_secret("FORTNITE_API_KEY")
    API_FORTNITE_KEY = get_secret("API_FORTNITE_KEY")

    # Player Stats
    response = requests.get(
        "https://fortnite-api.com/v2/stats/br/v2",
        headers={"Authorization": FORTNITE_API_KEY},
        params={
            "name": username,
            "accountType": "epic",
            "timeWindow": "lifetime"
        }
    )
    stat_data = response.json()['data']['stats']['all']['overall']
    data['wins']         = stat_data['wins']
    data['kd']         = round(stat_data['kd'], 2)
    data['kills']       = stat_data['kills']
    data['timePlayed'] = stat_data['minutesPlayed']
    data['winRate']      = round(stat_data['winRate'], 1)
    data['outlived']     = stat_data['playersOutlived']

    # Map
    response = requests.get(
        "https://fortnite-api.com/v1/map",
        headers={"Authorization": FORTNITE_API_KEY},
    )
    map_data = response.json()
    data['mapURL'] = map_data['data']['images']['blank']

    # Shop
    response = requests.get(
        "https://fortnite-api.com/v2/shop",
        headers={"Authorization": FORTNITE_API_KEY},
    )
    shop_data = response.json()
    data['skinData'] = get_random_skin_data(shop_data)

    # Season
    response = requests.get(
        "https://prod.api-fortnite.com/api/v1/season",
        headers={"x-api-key": API_FORTNITE_KEY},
    )
    season_data = response.json()
    data['seasonNum']   = season_data['seasonNumber']
    data['seasonStart'] = season_data['seasonDateBegin']
    data['seasonEnd']   = season_data['seasonDateEnd']

    return data

def get_random_skin_data(data):
    entries = data['data']['entries']
    skins = []
    for entry in entries:
        skin = {}
        try:
            if entry['brItems'][0]['type']['value'] == "outfit":
                skin['name'] = entry['brItems'][0]['name']
                skin['rarity'] = entry['brItems'][0]['rarity']['value']
                skin['image'] = entry['brItems'][0]['images']['icon']
                skin['cost'] = entry['finalPrice']
                skins.append(skin)
        except Exception:
            pass
    return skins[random.randint(0, len(skins) - 1)]

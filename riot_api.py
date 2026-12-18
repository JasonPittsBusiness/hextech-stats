import asyncio
import os

import httpx
from dotenv import load_dotenv

AMERICAS_BASE_URL = "https://americas.api.riotgames.com"
NA1_BASE_URL = "https://na1.api.riotgames.com"

DEFAULT_QUEUE = "solo"

RIOT_QUEUES = {
    "solo": "RANKED_SOLO_5x5",
    "flex": "RANKED_FLEX_SR",
    "5s": "RANKED_PREMADE_5x5",
    "premade": "RANKED_PREMADE_5x5",
}

load_dotenv()


async def get_account(game_name, tag_line):
    """Returns the PUUID, game name and tag line for a Riot account in a dictionary"""
    riot_api_key = os.getenv("RIOT_API_KEY")

    headers = {"X-Riot-Token": riot_api_key}
    async with httpx.AsyncClient(headers=headers) as session:
        response = await session.get(
            f"{AMERICAS_BASE_URL}/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
        )
        if response.status_code != 200:
            return None
        account = response.json()
        return account


async def get_rank_data(puuid):
    riot_api_key = os.getenv("RIOT_API_KEY")

    headers = {"X-Riot-Token": riot_api_key}
    async with httpx.AsyncClient(headers=headers) as session:
        response = await session.get(
            f"{NA1_BASE_URL}/lol/league/v4/entries/by-puuid/{puuid}"
        )
        rank_data = response.json()
        return rank_data


async def main():
    load_dotenv()
    account = await get_account("Alseus", "NA1")
    rank_data = await get_rank_data(account["puuid"])
    return rank_data


if __name__ == "__main__":
    print(asyncio.run(main()))

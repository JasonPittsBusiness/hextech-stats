from fastapi import FastAPI

import database
import riot_api


async def lifespan(app: FastAPI):
    await database.init_db()
    yield


app = FastAPI(lifespan=lifespan)


async def update_ranks(puuid, queue_type=riot_api.RIOT_QUEUES["solo"]):
    """Updates a players ranks in the database if there are changes always hits Riot API"""
    rank_data = await riot_api.get_rank_data(puuid)
    return_rank_data = None
    for rank in rank_data:
        old_rank_data = await database.get_rank(
            puuid, rank["queueType"], stale_check=False
        )
        new_rank_data = (
            rank["tier"],
            rank["rank"],
            rank["leaguePoints"],
        )
        if queue_type == rank["queueType"]:
            return_rank_data = (
                rank["tier"],
                rank["rank"],
                rank["leaguePoints"],
            )
        if old_rank_data != new_rank_data:
            await database.upsert_rank(
                puuid,
                rank["queueType"],
                rank["tier"],
                rank["rank"],
                rank["leaguePoints"],
            )
            await database.insert_rank_history(
                puuid,
                rank["queueType"],
                rank["tier"],
                rank["rank"],
                rank["leaguePoints"],
            )

    return return_rank_data


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/rank/{game_name}/{tag_line}")
async def read_rank(game_name: str, tag_line: str):
    account = await riot_api.get_account(game_name, tag_line)
    await database.upsert_player(
        account["puuid"], account["gameName"], account["tagLine"]
    )
    await update_ranks(account["puuid"])
    return await riot_api.get_rank_data(account["puuid"])

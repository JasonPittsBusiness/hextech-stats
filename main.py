from fastapi import FastAPI

import riot_api

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/rank/{game_name}/{tag_line}")
async def read_rank(game_name: str, tag_line: str):
    account = await riot_api.get_account(game_name, tag_line)
    return await riot_api.get_rank_data(account["puuid"])

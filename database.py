import asyncio

import aiosqlite

HEXTECH_DB = "hextech.db"


async def init_db():
    async with aiosqlite.connect(HEXTECH_DB) as db:
        await db.execute(
            """CREATE TABLE IF NOT EXISTS players(
            puuid TEXT PRIMARY KEY,
            game_name TEXT COLLATE NOCASE,
            tag_line TEXT COLLATE NOCASE
            )"""
        )
        await db.execute(
            """CREATE TABLE IF NOT EXISTS ranks(
            puuid TEXT,
            queue_type TEXT,
            tier TEXT,
            rank TEXT,
            league_points INTEGER,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(puuid, queue_type)
            )"""
        )
        await db.execute(
            """CREATE TABLE IF NOT EXISTS rank_history(
            puuid TEXT,
            queue_type TEXT,
            tier TEXT,
            rank TEXT,
            league_points INTEGER,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(puuid, queue_type, updated_at)
            )"""
        )


async def upsert_player(puuid, game_name, tag_line):
    data = (puuid, game_name, tag_line)
    async with aiosqlite.connect(HEXTECH_DB) as db:
        await db.execute(
            """INSERT INTO players (puuid, game_name, tag_line)
            VALUES(?, ?, ?)
            ON CONFLICT(puuid)
            DO UPDATE SET
                game_name = excluded.game_name,
                tag_line = excluded.tag_line""",
            data,
        )
        await db.commit()


async def get_player(game_name, tag_line):
    async with aiosqlite.connect(HEXTECH_DB) as db:
        data = (game_name, tag_line)
        cursor = await db.execute(
            """SELECT puuid, game_name, tag_line
            FROM players
            WHERE game_name = ?
            AND tag_line = ?""",
            data,
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return row


async def upsert_rank(puuid, queue_type, tier, rank, league_points):
    data = (puuid, queue_type, tier, rank, league_points)
    async with aiosqlite.connect(HEXTECH_DB) as db:
        await db.execute(
            """INSERT INTO ranks (puuid, queue_type, tier, rank, league_points)
            VALUES(?, ?, ?, ?, ?)
            ON CONFLICT(puuid, queue_type)
            DO UPDATE SET tier =
                excluded.tier,
                rank = excluded.rank,
                league_points = excluded.league_points,
                updated_at = CURRENT_TIMESTAMP""",
            data,
        )
        await db.commit()


async def get_rank(puuid, queue_type, stale_check=True):
    async with aiosqlite.connect(HEXTECH_DB) as db:
        data = (puuid, queue_type)
        query = """SELECT tier, rank, league_points
                    FROM ranks
                    WHERE puuid = ?
                    AND queue_type = ?"""
        if stale_check:
            query += " AND updated_at > datetime('now', '-60 seconds')"
        cursor = await db.execute(
            query,
            data,
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return row


async def insert_rank_history(puuid, queue_type, tier, rank, league_points):
    data = (puuid, queue_type, tier, rank, league_points)
    async with aiosqlite.connect(HEXTECH_DB) as db:
        await db.execute(
            """INSERT INTO rank_history (puuid, queue_type, tier, rank, league_points)
            VALUES(?, ?, ?, ?, ?)""",
            data,
        )
        await db.commit()


async def get_rank_history(puuid, queue_type, hours):
    """Returns the player rank in a queue as of so many hours ago"""
    async with aiosqlite.connect(HEXTECH_DB) as db:
        data = (puuid, queue_type, f"-{hours} hours")
        cursor = await db.execute(
            """SELECT tier, rank, league_points
                    FROM rank_history
                    WHERE puuid = ?
                    AND queue_type = ?
                    AND updated_at < datetime('now', ?)
                    ORDER BY updated_at DESC
                    LIMIT 1""",
            data,
        )
        row = await cursor.fetchone()
        if row is None:
            return await get_oldest_rank_history(puuid, queue_type)
        return row


async def get_oldest_rank_history(puuid, queue_type):
    """Returns the oldest player rank in a queue"""
    async with aiosqlite.connect(HEXTECH_DB) as db:
        data = (puuid, queue_type)
        cursor = await db.execute(
            """SELECT tier, rank, league_points
                    FROM rank_history
                    WHERE puuid = ?
                    AND queue_type = ?
                    ORDER BY updated_at ASC
                    LIMIT 1""",
            data,
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return row


if __name__ == "__main__":
    asyncio.run(init_db())

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 開発中は全許可でOK
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/player/{player_id}")
def get_player(player_id: str):
    url = f"https://statsapi.mlb.com/api/v1/people/{player_id}?hydrate=stats(group=[hitting,pitching],type=[career])"
    response = requests.get(url)

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="MLB APIへのアクセスに失敗しました。")

    data = response.json()

    # "people"キーがない場合はエラーを返す
    if "people" not in data or not data["people"]:
        raise HTTPException(status_code=404, detail=f"指定したID({player_id})の選手データが見つかりません。")

    player_data = data["people"][0]
    stats = player_data.get("stats", [])

    # 成績を抽出（例：打者の場合）
    hitting = {}
    if stats and len(stats) > 0 and "splits" in stats[0]:
        hitting = stats[0]["splits"][0]["stat"]

    return {
        "name": player_data.get("fullName"),
        "team": player_data.get("currentTeam", {}).get("name", "不明"),
        "stats": {
            "homeRuns": hitting.get("homeRuns", 0),
            "hits": hitting.get("hits", 0),
        },
        "milestones": [],
    }

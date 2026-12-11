"""
Small FastAPI backend for Quests.

Endpoints:
    POST /quests              -> create a quest (hearts must be 1-3)
    GET  /quests/{quest_id}   -> fetch a quest (404 if unknown ID)
    GET  /                    -> tiny test page (frontend) to try the API

Run:
    pip install fastapi uvicorn
    uvicorn app:app --reload

Then open:
    http://127.0.0.1:8000/        (test page)
    http://127.0.0.1:8000/docs    (Swagger UI)

Test from command line:
    curl -X POST http://127.0.0.1:8000/quests \
         -H "Content-Type: application/json" \
         -d '{"title": "Defeat the dragon", "hearts": 3}'

    curl http://127.0.0.1:8000/quests/1
    curl http://127.0.0.1:8000/quests/999        # -> 404
    curl -X POST http://127.0.0.1:8000/quests \
         -H "Content-Type: application/json" \
         -d '{"title": "Bad quest", "hearts": 5}' # -> 422 (validation error)
"""

from typing import Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Quests API")

# In-memory "database"
quests_db: Dict[int, dict] = {}
next_id = 1


class QuestCreate(BaseModel):
    title: str = Field(..., min_length=1, description="Name of the quest")
    description: Optional[str] = None
    hearts: int = Field(..., ge=1, le=3, description="Hearts must be between 1 and 3")


class QuestResponse(QuestCreate):
    id: int


@app.post("/quests", response_model=QuestResponse, status_code=201)
def create_quest(quest: QuestCreate):
    global next_id
    new_quest = {"id": next_id, **quest.model_dump()}
    quests_db[next_id] = new_quest
    next_id += 1
    return new_quest


@app.get("/quests/{quest_id}", response_model=QuestResponse)
def get_quest(quest_id: int):
    quest = quests_db.get(quest_id)
    if quest is None:
        raise HTTPException(status_code=404, detail=f"Quest {quest_id} not found")
    return quest


# ---------- Simple frontend to test the API ----------
TEST_PAGE = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Quest API Tester</title>
  <style>
    body { font-family: sans-serif; max-width: 520px; margin: 40px auto; padding: 0 16px; }
    input, textarea, button { display: block; width: 100%; margin: 6px 0; padding: 8px; box-sizing: border-box; }
    pre { background: #f4f4f4; padding: 10px; white-space: pre-wrap; }
    hr { margin: 24px 0; }
  </style>
</head>
<body>
  <h2>Create Quest (POST /quests)</h2>
  <input id="title" placeholder="Title">
  <textarea id="desc" placeholder="Description (optional)"></textarea>
  <input id="hearts" type="number" placeholder="Hearts (1-3)">
  <button onclick="createQuest()">Create</button>

  <hr>

  <h2>Get Quest (GET /quests/{id})</h2>
  <input id="qid" type="number" placeholder="Quest ID">
  <button onclick="getQuest()">Fetch</button>

  <h3>Response</h3>
  <pre id="out">-</pre>

<script>
const out = document.getElementById("out");

async function show(res) {
  const body = await res.json();
  out.textContent = "Status: " + res.status + "\\n" + JSON.stringify(body, null, 2);
}

async function createQuest() {
  const res = await fetch("/quests", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: document.getElementById("title").value,
      description: document.getElementById("desc").value || null,
      hearts: parseInt(document.getElementById("hearts").value)
    })
  });
  show(res);
}

async function getQuest() {
  const id = document.getElementById("qid").value;
  show(await fetch("/quests/" + id));
}
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def test_page():
    return TEST_PAGE

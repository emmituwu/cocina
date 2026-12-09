import app.api.recipes as recipes_api
from app.services.ai_service import AIUnavailable

RECETA = {
    "name": "Tortilla de papas",
    "description": "La clásica, jugosa por dentro.",
    "ingredients": ["4 papas", "5 huevos", "sal, pimienta y aceite"],
    "instructions": ["Cortá las papas.", "Freílas a fuego medio.", "Sumá los huevos y dalo vuelta."],
    "cooking_time": "30 minutos",
    "prep_time": "10 minutos",
    "difficulty": "Media",
    "servings": "4 porciones",
    "calories": "380 kcal por porción",
}


def fake_ai(calls):
    async def generate(description, filters, remix=False):
        calls.append((description, filters, remix))
        return dict(RECETA)
    return generate


def test_recommend_requires_login(client):
    r = client.post("/recipes/recommend", json={"ingredients": ["algo rico"]})
    assert r.status_code == 401


def test_recommend_uses_ai_when_no_preloaded(client, ana, monkeypatch):
    calls = []
    monkeypatch.setattr(recipes_api, "check_preloaded_recipes", lambda d, f: None)
    monkeypatch.setattr(recipes_api, "generate_recipe_with_ai", fake_ai(calls))

    r = client.post("/recipes/recommend", json={"ingredients": ["papas y huevos", "Vegetariano"]}, headers=ana)

    assert r.status_code == 200
    assert r.json()["name"] == "Tortilla de papas"
    assert r.json()["created_by_ai"] is True
    assert calls == [("papas y huevos", ["Vegetariano"], False)]


def test_remix_skips_preloaded(client, ana, monkeypatch):
    calls = []
    monkeypatch.setattr(recipes_api, "check_preloaded_recipes", lambda d, f: {"name": "no debería usarse"})
    monkeypatch.setattr(recipes_api, "generate_recipe_with_ai", fake_ai(calls))

    r = client.post("/recipes/recommend", json={"ingredients": ["pasta"], "remix": True}, headers=ana)

    assert r.status_code == 200
    assert calls[0][2] is True


def test_ai_down_returns_clear_error(client, ana, monkeypatch):
    async def broken(*args, **kwargs):
        raise AIUnavailable("caída")

    monkeypatch.setattr(recipes_api, "check_preloaded_recipes", lambda d, f: None)
    monkeypatch.setattr(recipes_api, "generate_recipe_with_ai", broken)

    r = client.post("/recipes/recommend", json={"ingredients": ["sushi"]}, headers=ana)

    assert r.status_code == 503
    assert "IA" in r.json()["detail"]


def test_recommend_validates_input(client, ana):
    assert client.post("/recipes/recommend", json={"ingredients": []}, headers=ana).status_code == 422
    assert client.post("/recipes/recommend", json={"ingredients": ["x" * 301]}, headers=ana).status_code == 422


def test_save_list_and_delete(client, ana):
    saved = client.post("/recipes", json=RECETA, headers=ana)
    assert saved.status_code == 201
    recipe_id = saved.json()["id"]
    # Un ingrediente con comas no se parte al guardarlo
    assert saved.json()["ingredients"] == RECETA["ingredients"]

    mine = client.get("/recipes", headers=ana).json()
    assert [r["id"] for r in mine] == [recipe_id]

    assert client.delete(f"/recipes/{recipe_id}", headers=ana).status_code == 204
    assert client.get("/recipes", headers=ana).json() == []


def test_recipes_are_private(client, ana, beto):
    recipe_id = client.post("/recipes", json=RECETA, headers=ana).json()["id"]

    assert client.get("/recipes", headers=beto).json() == []
    assert client.get(f"/recipes/{recipe_id}", headers=beto).status_code == 404
    assert client.delete(f"/recipes/{recipe_id}", headers=beto).status_code == 404
    assert client.get(f"/recipes/{recipe_id}", headers=ana).status_code == 200


def test_list_requires_login(client):
    assert client.get("/recipes").status_code == 401

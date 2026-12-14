"""The API process serves the built React app: real files as is, unknown pages fall back to index.html."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.db.session import open_database
from app.db.seed_if_empty import seed_catalog_if_empty
from app.spa_static_files import mount_frontend


def build_app(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<div id=root>spa</div>")
    (dist / "assets" / "app.js").write_text("console.log(1)")
    (tmp_path / "secret.txt").write_text("outside")
    app = FastAPI()

    @app.get("/api/ping")
    def ping() -> dict[str, str]:
        return {"ok": "yes"}

    assert mount_frontend(app, dist)
    return TestClient(app)


def test_serves_files_and_falls_back_to_index_for_client_routes(tmp_path):
    client = build_app(tmp_path)
    assert client.get("/assets/app.js").text == "console.log(1)"
    assert "spa" in client.get("/gio-hang").text
    assert "spa" in client.get("/san-pham/3").text
    assert "spa" in client.get("/").text


def test_api_routes_win_and_unknown_api_paths_are_404_not_html(tmp_path):
    client = build_app(tmp_path)
    assert client.get("/api/ping").json() == {"ok": "yes"}
    assert client.get("/api/nope").status_code == 404


def test_cannot_read_files_outside_dist(tmp_path):
    client = build_app(tmp_path)
    res = client.get("/..%2Fsecret.txt")
    assert "outside" not in res.text


def test_no_build_means_nothing_is_mounted(tmp_path):
    assert mount_frontend(FastAPI(), tmp_path / "missing") is False


def test_seed_runs_only_on_an_empty_catalog():
    conn = open_database(":memory:")
    assert seed_catalog_if_empty(conn) > 0
    conn.execute("UPDATE products SET stock = 1 WHERE id = 1")
    assert seed_catalog_if_empty(conn) == 0  # a second start must not wipe real stock
    assert conn.execute("SELECT stock FROM products WHERE id = 1").fetchone()[0] == 1


def test_nul_byte_in_path_serves_the_app_instead_of_500(tmp_path):
    client = build_app(tmp_path)
    res = client.get("/a%00b")
    assert res.status_code == 200 and "spa" in res.text

from fastapi.testclient import TestClient

from memento.main import create_app


def test_frontend_files_spa_fallback_and_no_escape(tmp_path, settings):
    static = tmp_path / "static"
    static.mkdir()
    (static / "index.html").write_text("<html>app</html>")
    (static / "favicon.svg").write_text("<svg/>")
    (tmp_path / "secret.txt").write_text("secret")
    client = TestClient(create_app(settings.model_copy(update={"static_dir": static})))

    assert client.get("/favicon.svg").text == "<svg/>"
    assert client.get("/journal").text == "<html>app</html>"
    assert client.get("/..%2Fsecret.txt").text == "<html>app</html>"
    assert client.get("/a%00b").text == "<html>app</html>"
    assert client.get("/" + "a" * 5000).text == "<html>app</html>"
    assert client.get("/api/unknown").status_code == 404
    assert client.get("/api/health").status_code == 200

from agendapop.ui.settings import secret_start_dir


def test_prefers_config_dir_with_json(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / "cfg" / "agendapop").mkdir(parents=True)
    (tmp_path / "cfg" / "agendapop" / "client_secret.json").write_text("{}")
    assert secret_start_dir("") == tmp_path / "cfg" / "agendapop"


def test_uses_current_value_folder(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    f = tmp_path / "x" / "c.json"
    f.parent.mkdir()
    f.write_text("{}")
    assert secret_start_dir(str(f)) == f.parent


def test_falls_back_to_downloads(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    monkeypatch.setenv("HOME", str(tmp_path))
    assert secret_start_dir("") == tmp_path / "Downloads"


def test_default_secret_found_in_config(tmp_path, monkeypatch):
    from agendapop.ui.settings import default_secret_path
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    assert default_secret_path() == ""
    (tmp_path / "agendapop").mkdir(exist_ok=True)
    (tmp_path / "agendapop" / "client_secret.json").write_text("{}")
    assert default_secret_path() == str(tmp_path / "agendapop" / "client_secret.json")

import json

import pytest
from streamlit.testing.v1 import AppTest

pytestmark = pytest.mark.ui


def value(app, label):
    assert not app.exception
    return next(m.value for m in app.metric if m.label == label)


def test_console_and_skip():
    app = AppTest.from_file("../app.py", default_timeout=20).run()
    assert value(app, "Peak after dispatch") == "2,199.9 kW"
    assert value(app, "Homes selected") == "667"
    traces = json.loads(app.get("plotly_chart")[0].proto.spec)["data"]
    assert [len(t["x"]) for t in traces] == [14, 14, 1]
    assert traces[1]["y"] == [2200] * 14
    assert traces[2]["x"] == ["20:00"] and traces[2]["y"] == [2199.9]
    assert len(app.get("download_button")) == 1
    app.radio(key="enrolled").set_value(350).run()
    assert value(app, "Remaining overload") == "95.0 kW"
    assert app.warning
    app.radio(key="enrolled").set_value(700).run()
    app.number_input(key="skip_count").set_value(33).run()
    assert value(app, "Remaining overload") == "0.0 kW"
    app.button(key="skip").click().run()
    assert value(app, "Remaining overload") == "0.2 kW"
    assert value(app, "Available") == "199.8 kW"
    app.run()
    assert value(app, "Homes selected") == "666"
    app.slider(key="charge").set_value(80).run()
    assert value(app, "Lowest projected charge") == "—"
    assert value(app, "Remaining overload") == "200.0 kW"
    app.slider(key="charge").set_value(100).run()
    assert value(app, "Available") == "199.8 kW"
    app.button(key="undo").click().run()
    assert value(app, "Remaining overload") == "0.0 kW"


def test_all_skipped_and_preset_change():
    app = AppTest.from_file("../app.py", default_timeout=20).run()
    app.number_input(key="skip_count").set_value(700).run()
    assert value(app, "Homes selected") == "0"
    app.radio(key="enrolled").set_value(350).run()
    assert value(app, "Homes selected") == "0"
    assert app.number_input(key="skip_count").value == 350

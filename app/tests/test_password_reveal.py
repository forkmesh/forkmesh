#!/usr/bin/env python3
"""Login and signup share one animated show/hide control for the password."""

from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / "public"

def _flat(name):
    return " ".join((PUBLIC / name).read_text(encoding="utf-8").split())


PAGES = {
    "login": (_flat("login.html"), "password"),
    "signup": (_flat("signup.html"), "acct-pass"),
}
CSS = (PUBLIC / "password-reveal.css").read_text(encoding="utf-8")
JS = (PUBLIC / "password-reveal.js").read_text(encoding="utf-8")
LOGIN_JS = (PUBLIC / "login.js").read_text(encoding="utf-8")
SIGNUP_JS = (PUBLIC / "signup.js").read_text(encoding="utf-8")


def test_each_page_loads_the_shared_assets_and_marks_up_the_toggle():
    for html, input_id in PAGES.values():
        assert '<link rel="stylesheet" href="/password-reveal.css" />' in html
        assert '<script src="/password-reveal.js?v=${version}" defer></script>' in html
        assert 'class="password-reveal-pill"' in html
        assert f'id="{input_id}"' in html and "password-reveal-input" in html
        assert f'data-password-reveal aria-controls="{input_id}"' in html
        assert 'aria-pressed="false"' in html
        assert html.index(f'id="{input_id}"') < html.index(
            f'aria-controls="{input_id}"'
        )
        assert 'class="eye-path"' in html and 'class="eye-pupil"' in html
        assert 'class="eye-lashes"' in html


def test_old_per_page_toggles_are_gone():
    for html, _ in PAGES.values():
        assert "password-toggle" not in html
    assert "password-toggle" not in LOGIN_JS and "passwordToggle" not in LOGIN_JS
    assert "acct-pass-toggle" not in SIGNUP_JS


def test_css_animates_a_pill_and_uses_theme_variables():
    assert '.password-field[data-revealed="true"] .password-reveal-pill' in CSS
    assert "width: calc(100% - 6px)" in CSS
    assert 'aria-pressed="false"] .eye-pupil' in CSS
    assert "var(--auth-action-bg)" in CSS and "var(--auth-action-text)" in CSS
    assert "var(--auth-field-bg)" in CSS and "var(--auth-text)" in CSS
    assert "prefers-reduced-motion: reduce" in CSS


def test_script_flips_type_labels_and_state():
    assert 'input.type = reveal ? "text" : "password"' in JS
    assert '"Hide password"' in JS and '"Show password"' in JS
    assert '"aria-pressed"' in JS and '"data-revealed"' in JS
    assert "prefers-reduced-motion: reduce" in JS

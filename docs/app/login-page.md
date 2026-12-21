# The login page

Part of [the App docs](README.md). `app/public/login.html` is the sign-in
form at `/login`. It loads the shared
auth stylesheet `www/public/auth-page-theme.css` and the map backdrop from
`www/public/auth-mesh.js` ([docs/www/auth-mesh.md](../www/auth-mesh.md)).

| Path | Responsibility |
| --- | --- |
| `app/public/login.html` | Markup, inline styles, per-theme palette |
| `app/public/login.js` | Validation, sign-in, localhost demo login |
| `app/public/password-reveal.js`, `app/public/password-reveal.css` | The animated show/hide eye shared with `signup.html` |
| `app/tests/test_auth_pages_frontend.py` | Static contracts for the login and signup pages |
| `app/tests/test_web_issue_new_route.py` | Signed-in `/login` redirect |

## Styling rules

- The card is a bordered frame (`.auth-card`) around an inset panel
  (`.auth-card-body`); fields and the primary button share one height.
- The palette is declared as the shared `--auth-*` tokens: dark values on
  `body[data-fm-auth]`, light values on `html.light body[data-fm-auth]`.
  `auth-page-theme.css` loads after the inline styles and its `html.light`
  rules are unlayered, so a light colour set directly on an element loses;
  set the token instead. Page-only tokens use the same prefix.
- Both themes are neutral (no glow, grey focus ring).
- Autofilled fields keep their colours via an inset box-shadow and
  `-webkit-text-fill-color`; the focused autofill rule repeats the focus ring.

Password fields get the show/hide control from `password-reveal.css` and
`password-reveal.js`, shared with the signup page. Markup is a
`.password-field` holding the input (`.password-reveal-input`), a
`.password-reveal-pill` and a `button[data-password-reveal]` whose
`aria-controls` names the input. The script flips the input type, sets
`aria-pressed` and `data-revealed`, and morphs the eyelid path; the CSS grows
the pill and scales the pupil from those attributes, using the `--auth-*`
tokens so both themes work. A page that lacks the button or the script keeps a
plain password field, and `prefers-reduced-motion` turns the animation off.

The "Local demo login" box renders only on `localhost` and `127.0.0.1`
(`demoLoginAllowed()` in `login.js`).

After a confirmed login, an explicit local `next` path takes priority, followed
by a same-origin referrer. Without either, the browser opens `/dashboard`
directly rather than loading the homepage first.

Opening `/login` while already signed in goes to `/dashboard` instead of
showing the form (issue #737). `leaveIfSignedIn()` checks the stored session
with `GET /api/accounts/sessions` first, so a stale local marker still gets the
form. A `?next=` address keeps the form: gated pages bounce here with one and
a redirect could loop.

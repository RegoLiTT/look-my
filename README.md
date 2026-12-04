# Look My

**English** · [Français](README.fr.md)

**Check whether your email appears in known data breaches, from your browser, on your own machine.**
Local web app · Windows/Linux · Python 3.10+ · no extra dependencies.

> A missing result never guarantees there was no breach. A source error is not a negative result.

The interface is currently in French. An English interface is on the roadmap.

## Download, unzip, run

**[Download the latest ready-to-run release](https://github.com/RegoLiTT/look-my/releases/latest)**

1. Under **Assets**, take `look-my-windows-x64.zip` or `look-my-linux-x64.zip`.
2. Unzip the whole archive. Keep `_internal` next to the program.
3. Windows: double-click **LookMy.exe**. Linux: run **LookMy** (allow execution in file properties if needed).
4. Your browser opens the guide: **one or more people → emails → free sources or API key**.

Python is bundled in these archives. Linux x64 requires glibc 2.35+ (Ubuntu 22.04+ or compatible). Windows x64 is built and smoke-tested on the GitHub Windows runner; the executable is not signed, so Windows SmartScreen may warn you. No ARM/macOS build is provided.

Free mode works without a key. For HIBP, the guide opens the official site and gives you a field to paste the key. No terminal setup needed.

### Source version (developers)
**Code → Download ZIP**, unzip, then use `Lancer-Windows.cmd` or `sh Lancer-Linux.sh`. This requires Python 3.10+. You can also run `python3 app.py` / `py -3 app.py`.
To stop: close the console or press **Ctrl+C**. Closing only the browser tab does not stop the server.

## Free, with a paid option
The software is free. You may pay a subscription directly to a provider.

| Source | Plan | Key | Feature |
|---|---|---|---|
| XposedOrNot | Free, personal/low volume | No | Email lookup and metadata |
| Have I Been Pwned | Provider subscription | Yes | Email lookup and metadata |

The same breach can appear in both sources. The total counts reports, not unique breaches.

### Profiles and API keys
Everything happens in **Configurer / mes profils** (settings and profiles): official key link, masked input, source selection. The key stays in memory until the app stops; enter it again at next launch. The provider checks the key and plan on the first search, not the guide.

Several profiles let you pick one person at a time. They are not isolated user accounts. Phone and username are shown as unavailable, with no simulated search.

**Remember names and emails** is optional and off by default. If enabled, they are stored unencrypted in your user preferences: `%LOCALAPPDATA%/look-my/settings.json` on Windows, `$XDG_CONFIG_HOME/look-my/settings.json` or `~/.config/look-my/settings.json` on Linux. **Effacer mes préférences** (clear my preferences) deletes this file and the key entered in the session.

The legacy `HIBP_API_KEY` environment variable still works for advanced users; the clear button does not remove it.

## Reading the results
- **Match**: an association reported by the provider, not proof of current access to the account.
- **Breach date**: date or year given by the source, never invented.
- **Added to source**: HIBP's date added, not necessarily the real discovery date.
- **Volume**: total records in the breach, not for this person.
- **Confidence**: verification stated by the source, not a computed certainty.
- **Estimated severity**: critical for financial/health/sensitive identity categories; high for passwords; moderate for other data; undetermined without categories. Indicative, not standardized.
- Fabricated HIBP breaches and spam lists are flagged explicitly.

Categories stay in the provider's language. The JSON export contains potentially sensitive metadata: keep it private. The searched address is not added to it.

## Privacy and limits
- For yourself, or with the person's consent.
- The full email is sent over HTTPS **only to the selected sources**. Their logging policies apply.
- The server binds to `127.0.0.1`: personal local use, not public or multi-user hosting.
- No search history, telemetry, CDN or search log. Only local preferences and optional profiles.
- Results stay in memory until you close or reload; exported to disk only when you ask.
- No raw breach content or leaked passwords are ever retrieved.
- One search at a time, minimum 6 seconds between searches, quota errors shown without workaround or automatic retry.
- Partial coverage: HIBP excludes some sensitive or removed breaches from its public API.
- Phone, username, first name and domain are **not supported in v0.x**. A first name alone is too ambiguous.

## Troubleshooting
| Problem | Fix |
|---|---|
| Python not found | Install Python, try `py -3` on Windows or `python3` on Linux |
| Port in use | Add `--port 8766` to the command |
| No browser opens | Open the printed address; `--no-browser` option available |
| Quota reached | Wait for the provider's quota to reset |
| HIBP refused | Check key/plan and restart from the configured terminal |
| Source unreachable | Check Internet/proxy; result is undetermined |

## Give an AI only the file it needs

**[Pick my AI work file](ai/README.md)** (in French)

| Task | Ready-to-attach file |
|---|---|
| Design, colors, layout | [design.md](ai/packs/design.md) |
| Guide and interactions | [interface.md](ai/packs/interface.md) |
| Security | [securite.md](ai/packs/securite.md) |
| APIs and breach severity | [sources.md](ai/packs/sources.md) |
| Profiles and preferences | [profils.md](ai/packs/profils.md) |
| ZIP and installation | [installation.md](ai/packs/installation.md) |

Each file holds the instructions, the relevant contracts and the related code. No need to attach the whole project to change the design. Packs are generated from the code and their sync is checked on GitHub.

For an AI with repository access, [AGENTS.md](AGENTS.md) describes a targeted read. The [handoff](docs/HANDOFF.md) describes the full architecture when needed.

Tests, with no real email and no paid key:
```bash
python -m unittest discover -s tests -v
python scripts/ai_packs.py
python scripts/ai_packs.py --check
```
Use `python3` or `py -3` depending on your system.

## Attribution
API contracts checked on 12 October 2026:
- XposedOrNot: https://xposedornot.com/api_doc
- Have I Been Pwned, by Troy Hunt: https://haveibeenpwned.com/API/v3
- HIBP data: attribution per the API documentation, CC BY 4.0.

Prices, availability and terms may change. Check XposedOrNot's terms before commercial or heavy use. Code under MIT; data subject to its providers' terms.

# 🎵 Concert Finder

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ai110-concert-finder-saniyalicorish.streamlit.app/)

> **Note:** the live app runs Gemini mode on my personal Gemini API key, which has a limited number of calls. If it hits that limit, Gemini mode stops working there until the quota resets; the rest of the app still works. To use Gemini mode without that limit, run the app locally with your own key (see [Use your own Gemini API key](#use-your-own-gemini-api-key)).

**Tell it your music taste, get artists you'd like who are touring near you, with tickets, top tracks and their latest setlist.**

Concert Finder is my final project for CodePath's AI110 (Applied AI) course. It extends my earlier [VibeMatcher](https://github.com/Slicorish/vibematcher-music-recommender) recommender into a multi-tool AI pipeline: it scores 3,042 real Spotify songs against a taste profile, ranks artists, then calls SeatGeek, Spotify and setlist.fm to build a concert plan. An optional Gemini agent can decide the tool calls on its own.

![Concert Finder web app in demo mode](docs/concert-finder.jpg)

## What it does

- **Explainable recommendations.** Every artist comes with the song that matched and a score breakdown (genre, mood, energy, valence…), not a black box.
- **Live concert data.** Upcoming shows by ZIP code + radius or city, with SeatGeek ticket links, Spotify top tracks, and the most recent setlist.
- **Agentic mode.** A Gemini agent with four typed tools plans its own calls, skips artists with no shows, and logs its full reasoning trace ([logs/agent_traces.md](music_recommender_startercode/logs/agent_traces.md)).
- **Guardrails and reliability.** Profile validation before any API call, a Spotify identity check on every artist shown, timeouts and a fallback model, and new-show alerts.
- **Tested.** 127 offline tests plus an evaluation script that runs against sample or live data.

## Tech stack

Python · Streamlit · Google Gemini (`google-genai`, function calling) · Spotify API (`spotipy`) · SeatGeek API · setlist.fm API · pandas · pytest · Mermaid ([architecture diagram](music_recommender_startercode/docs/architecture.md))

## How I used Claude Code

I used Claude Code throughout development as a pair programmer, while keeping the design decisions myself:

- **Design:** when results kept showing artists with no nearby shows, it checked which profiles had any SeatGeek shows and found the city filter only matched exact names. Its suggestion, ZIP code + radius search, became the app's default.
- **Debugging:** when the app timed out in Gemini mode, it tested each service on its own and traced the problem to Gemini returning 503s, not my code. I kept its fix: a 60-second timeout, a fallback model, and not caching failed runs.
- **Pushing back:** I rejected its first fallback design because it still waited 60 seconds on every run, and made the model configurable instead. I left out suggestions I couldn't fully explain, because I can't debug or defend code I don't understand.
- **Docs:** condensing the model card, updating the README, and drawing the architecture diagram.

More detail is in the [full README](music_recommender_startercode/README.md#reflection-on-ai-collaboration-and-system-design) and [ai_interactions.md](music_recommender_startercode/ai_interactions.md).

## Run it

```bash
cd music_recommender_startercode
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                       # then add your API keys (all optional)
streamlit run app.py                       # web app (demo mode works with no API keys)
python3 -m src.main festival_edm --demo    # CLI with sample data
python3 -m pytest                          # 127 tests, no network needed
```

`.env.example` lists the variables the app reads: `GEMINI_API_KEY`, `GEMINI_MODEL`, `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_REDIRECT_URI`, `SEATGEEK_CLIENT_ID`, `SEATGEEK_CLIENT_SECRET`, `SEATGEEK_MOCK` and `SETLISTFM_API_KEY`. Leave any of them empty to skip that service. API keys (Spotify, SeatGeek, setlist.fm, Gemini) are optional; see the [full README](music_recommender_startercode/README.md) for setup, sample output, evaluation results and the [model card](music_recommender_startercode/model_card.md).

### Use your own Gemini API key

Gemini mode ("Let Gemini choose the tool calls") is limited on the live app because it uses my key. To run it on your own machine with your own key:

1. Create a free API key in [Google AI Studio](https://aistudio.google.com/apikey).
2. In `music_recommender_startercode/.env`, set `GEMINI_API_KEY=` to your key. `GEMINI_MODEL` can stay empty; the app then uses `gemini-3.5-flash`.
3. Gemini mode uses live data, so also fill in `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` and `SEATGEEK_CLIENT_ID` (setlist.fm is optional).
4. Run `streamlit run app.py`, turn off **Demo mode**, choose **City name** under **Search by** (the agent doesn't do ZIP code searches), then turn on **Let Gemini choose the tool calls**.

Your `.env` file is listed in `.gitignore`, so your key stays on your machine.

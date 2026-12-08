# football-picks

NFL and college football predictions: winners, spreads, totals and NFL player props, compared with the sportsbooks every week. GitHub runs the models on a schedule and publishes the results to the **Line Check** website.

**Website:** https://hazalnova.github.io/football-picks/

## What runs when

**Scheduled runs are off as of Dec 8, 2026.** The website stays up with the last update, and **Run workflow** still works by hand. To turn the schedule back on, uncomment the `schedule:` lines at the top of `.github/workflows/update.yml`.

When it was on, the **Update picks** workflow (in the **Actions** tab) ran on this schedule. Lately GitHub has been starting scheduled runs 4 to 11 hours late, so each one is set well before it's needed, and even 11 hours late it finishes before the games it's for. Times are Central:

| Set for | What runs |
|---|---|
| Tuesday, about 2:15 AM | Post-game review, then this week's college picks |
| Thursday, about 2:15 AM | Review, NFL picks before Thursday night, and fresh college lines |
| Friday, about 9:15 PM | Fresh college lines before the Saturday games |
| Saturday, about 10:15 PM | NFL props with the final injury reports, before Sunday's games |
| Monday, about 4:15 AM | Grades Sunday's NFL games and refreshes Monday night's game |

These are standard-time hours (Nov to mid-March); during daylight time each is an hour later. For a game that's about to start, or for news that broke after the last run, run it yourself.

Every run saves the updated logs to the `data` folder and republishes the website. For college games, the first logged pick counts, so a later run never changes it. For NFL games, each run replaces the pick until kickoff, so the pick that counts is the last one before kickoff, made with the final injury reports and starting quarterbacks; the first pick's numbers are kept alongside it in the log. Nothing changes after kickoff.

After the notebooks, every run also does two more things:
1. **Top picks lists** (`scripts/top_picks.py`). Builds the lists on the website's **Top picks** tab from the models' own chances: the most likely winners, the best value against the sportsbook, risky underdogs, and, for the NFL, the most likely and the risky player milestones. With the `ODDS_API_KEY` secret, the milestones get the sportsbooks' prices too. Each game's entries lock at kickoff and are graded after the game in `data/top_picks_log.csv`, so the site can show whether "likely" really meant likely.
2. **AI news check** (`scripts/ai_notes.py`). Claude reads the lists, the latest results and the post-game reviews, searches the web for news the models can't see, like injuries and quarterback changes, and writes short notes with links. It also keeps a list of patterns it notices in `data/ai/lessons.json` and reads it again next run. That file is its memory. The AI only adds notes: it never changes a pick, a list or a model. Its lessons are ideas to test on past seasons first. It checks games where the model and Vegas favor different teams first, since that's usually where the model is missing news. This step needs the `ANTHROPIC_API_KEY` secret (see **Secrets**), and without it, it's skipped.
3. **Situation tester** (`scripts/situations.py`). Checks patterns on past seasons before anyone trusts them: 2010–2019, and 2020–2025, which the model never trained on. It runs a few built-in situations, like "the model and Vegas favor different teams," plus every AI lesson the AI could write as a test. Results show under **Top picks → Tested situations** and next to each lesson, and the AI reads them on its next run. Spreads and totals need about 54.5% in 2020–2025 to count as holding up; a winner pick has to beat Vegas's own chances by 3 points. The notebooks write the game history it uses to `data/history/`, which isn't saved to the repository.

**To run it now:** open **Actions → Update picks → Run workflow** (bookmark https://github.com/hazalnova/football-picks/actions/workflows/update.yml to jump straight there), choose what to run, and click the green button. On your phone, the GitHub app does the same thing: open the repository, then **Actions → Workflows → Update picks → Run workflow**. A run takes about 10–15 minutes. The choices:

| Choice | What it does | Good for |
|---|---|---|
| **both** | Everything for both leagues | Any time |
| **nfl** | Review, NFL picks, props and odds, Top picks, AI news | After Sunday's games (grades them), and before Monday or Thursday night |
| **college** | Review, college picks, Top picks, AI news | Before weekday college games (Tuesday to Friday) or Saturday |
| **review only** | The post-game review and the Top picks grading, no new picks | Rarely needed: the other choices do this too |

Every choice also republishes the website. Running extra times is safe: nothing changes after kickoff, and an extra NFL run before kickoff just updates the pick with the latest news. The only cost is a little of the AI and odds budgets.

**To see what a run did:** open the run in the **Actions** tab. The summary page shows what each notebook printed: this week's game cards, the scorecard and what was saved. The full notebooks, tables included, are under **Artifacts → notebooks-with-output**.

If a run fails, GitHub emails you. The picks keep running even if the post-game review can't get this week's play-by-play.

## What's where

| Folder | What's in it |
|---|---|
| `notebooks/` | The three notebooks the workflow runs: `game_review`, `ncaa_game_model` and `nfl_game_model` |
| `data/` | The pick logs, props log, Top picks log, review files, `props_champion.json` with the live props version, saved preseason and efficiency data, `odds/` with the saved sportsbook prop odds, `ai/lessons.json` with the AI's lessons, and `app_data/` with the website's data |
| `site/` | The website, `index.html`. It reads `nfl.json`, `cfb.json`, `top_picks.json` and `ai_notes.json` from `data/app_data/` when the workflow publishes it |
| `scripts/` | `run_notebook.py`, which runs a notebook from top to bottom the way Colab's **Run all** does; `top_picks.py`, which builds and grades the Top picks lists; `odds_api.py`, which gets sportsbook prop prices for the lists; `ai_notes.py`, the AI news check; and `situations.py`, the situation tester |
| `.github/workflows/` | `update.yml`, the schedule and steps |

## Changing things

- **The models:** edit a notebook here. To open it in Colab, choose **File → Open notebook → GitHub**, allow access to private repositories, and pick `hazalnova/football-picks`. Save it back with **File → Save a copy in GitHub**. The next run uses the new version.
- **The website:** edit `site/index.html`. Saving a change to it republishes the site within a couple of minutes, without running the models.
- **The schedule:** edit the `cron` lines at the top of `.github/workflows/update.yml`.
- **The Top picks lists:** the thresholds, like the 70% for "most likely" milestones, are in `SETTINGS` at the top of `scripts/top_picks.py`. The website's descriptions follow them.
- **Line movement:** the **How we're doing** tab shows whether the sportsbooks' line moved toward the model's number between its first pick and kickoff, the standard early sign that a model knows something (`scripts/line_moves.py`, run by `top_picks.py`). The NFL uses nflverse's closing lines; the college log saves the latest line every run until kickoff, starting December 2026.
- **Missing starters:** the NFL spread model also counts every other starter who won't play (Step 3, **Missing starters**): linemen, receivers, running backs and the defense, each weighted by his usual share of snaps. For the coming week it uses the official injury report and ESPN's live injury list. On 2020–2025 this cut the average spread miss from 10.08 to 10.03 points, better in all six seasons. Game cards list the starters who are out. For news later than the last run, add the player to `STARTERS_OUT` in that cell.
- **Starting quarterbacks:** the NFL notebook picks each team's starter for the coming week from the latest depth chart and injury news (Step 3), and lists every team where that differs from nflverse's projection. For news later than the last run, name the starter in `QB_OVERRIDES` in Step 3; it wins over everything else.
- **Injured teammates in the props:** each NFL run reads the official injury report and ESPN's live injury list. Players listed Out, Doubtful or on injured reserve are left out, and their targets and carries go to the teammates who play. A backup who's projected for 6+ carries or 4+ targets gets a prop even if his recent average is low. The **Player props** tab marks players whose volume goes up and names who's out. For news later than the last run, name the player in `PLAYERS_OUT` in Step 10.
- **The props challengers:** the NFL notebook grades a few versions of the props model every run (Step 9, `PROP_VARIANTS`) on this season's sportsbook lines, re-scored with only what was known before each game. One takes over the live props only when it's right at least 2 points more often than the live version over 400+ props with lines, and isn't worse on 2020–2025. The choice is saved in `data/props_champion.json`, and the website's **Player props** tab shows the table. To try another version, add it to `PROP_VARIANTS`. To keep the current version no matter what, set `PROMOTE_MIN` to a huge number, like `10**9`.
- **A situation to test:** add it to `BUILT_IN` in `scripts/situations.py`, using the fields and bets listed there.
- **The AI:** the instructions it follows are `SYSTEM` near the top of `scripts/ai_notes.py`. To use a different Claude model or allow more searches per run, add a repository variable under **Settings → Secrets and variables → Actions → Variables**: `AI_MODEL` (for example `claude-haiku-5-5`, which costs much less) or `AI_MAX_SEARCHES`, the most web searches per league in a run (8 unless set).

The copies of the notebooks in Google Drive are now just for trying things out. If you run them in Colab, they write to the old logs in Drive, not to this repository.

## Secrets

All the keys live under **Settings → Secrets and variables → Actions**. They never appear in the code, the logs or the website.

- **`CFBD_API_KEY`**: the college notebook refreshes its preseason data from CollegeFootballData with it. Without it, the notebook uses the saved preseason file in `data/cfbd/`, which covers the current season.
- **`ODDS_API_KEY`**: sportsbook player prop lines from The Odds API (free key at the-odds-api.com). The NFL notebook uses it for each prop's main line and prices (Step 10), and the Top picks script for the prices of the milestones on the lists. Each request costs a credit per prop type with data, so to stay inside the free plan's 500 credits a month, each game is fetched only once it's within 3 days of kickoff and at most every 12 hours: about 4 credits per game for the main lines, plus a few for the milestones, or roughly 350 a month. The run summary shows how many credits are left. If they run out, props show model chances only until the month resets. The saved odds are in `data/odds/nfl_prop_odds.json`.
- **`ANTHROPIC_API_KEY`**: turns on the AI news check. Create it in the Claude Console at platform.claude.com, under **Settings → API keys**. API use is billed in the Console, separately from a Claude chat subscription. With the default model, Claude Sonnet 5.5 ($2 per million tokens read, $10 per million written, plus $10 per 1,000 web searches), a run usually costs $0.50 to $1, or roughly $10 to $15 a month during the season. Each run's summary page shows its estimated cost. To cap spending, create the key in a Console workspace with a monthly spend limit.

## Data sources

nflverse (NFL games, players and lines), The Odds API (sportsbook player prop lines), sportsdataverse and CollegeFootballData (college games and play-by-play), and ESPN's public scoreboard for this week's college lines. The AI's news comes from Claude's web search, with links to each source. For fans and research, not betting advice.

# The Underdog

A multi-agent AI CLI tool that analyzes sports matchups for betting insights using the Agno framework.

## Quick Start

### 1. Install Dependencies

Dependencies are already installed, but if you need to reinstall:

```bash
pip3 install -r requirements.txt
```

### 2. Set Up OpenAI API Key

**Option A: Environment Variable (Recommended)**

```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Option B: Create a `.env` file**
Create a `.env` file in the project root:

```
OPENAI_API_KEY=your-api-key-here
```

**To get an OpenAI API key:**

1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key and use it above

**Optional: Reddit API Credentials (for enhanced Reddit access)**

For better Reddit integration, you can optionally set up Reddit API credentials:

```bash
export REDDIT_CLIENT_ID="your-reddit-client-id"
export REDDIT_CLIENT_SECRET="your-reddit-client-secret"
export REDDIT_USER_AGENT="UnderdogBettingAnalysis/1.0"
```

To get Reddit API credentials:

1. Go to https://www.reddit.com/prefs/apps
2. Click "create another app..." or "create app"
3. Choose "script" as the app type
4. Copy the client ID (under the app name) and client secret
5. Set the environment variables above

**Note:** Reddit credentials are optional. Without them, the Reddit Scout agent will use web search to find Reddit content.

### 3. Run the Analysis

**Interactive Mode (Recommended for first-time users):**

```bash
python3 main.py
```

This will prompt you to enter your query interactively.

**Command-Line Mode:**

Analyze a specific matchup:

```bash
python3 main.py --teams "UConn vs South Carolina" --sport "Women's College Basketball"
```

Analyze with a specific bet type:

```bash
python3 main.py --teams "Lakers vs Warriors" --sport "NBA" --bet-type "spread"
```

Analyze specific players:

```bash
python3 main.py --teams "UConn vs South Carolina" --players "Paige Bueckers" --bet-type "player props"
```

Use a custom query:

```bash
python3 main.py --query "College Football: Alabama vs Georgia spread bet"
```

**Available Options:**

- `--teams`: Teams or matchup (e.g., "UConn vs South Carolina")
- `--players`: Specific players to analyze (can specify multiple)
- `--bet-type`: Type of bet (spread, moneyline, over/under, player props, total, parlay)
- `--sport`: Sport type (e.g., "Women's College Basketball", "College Football", "NBA")
- `--query`: Custom query string (overrides other arguments)

**View all options:**

```bash
python3 main.py --help
```

## How It Works

The tool uses five specialized AI agents working together:

- **The Sharp**: Quantitative Analyst - Analyzes betting odds (spread, moneyline, over/under, player props) and historical trends (ATS records, head-to-head stats, player performance stats). Prioritizes finding relevant odds and statistics for specific players or bet types when mentioned.
- **The Insider**: News & Sentiment Reporter - Gathers injury reports, roster changes, weather conditions, and public sentiment/news narratives. If specific players are mentioned, searches for their injury status, recent form, and relevant news.
- **Reddit Scout**: Community Sentiment Analyst - Searches Reddit for discussions, threads, and community sentiment about teams, players, and matchups. Analyzes betting tips, public sentiment, contrarian opinions, and insider discussions from relevant sports subreddits.
- **Social Media Scout**: Social Platform Analyst - Searches social media platforms (Twitter/X, Instagram, TikTok) for public sentiment, trends, and discussions. Identifies viral posts, expert opinions, public betting sentiment, and social media narratives that might influence betting lines.
- **The Manager**: Syndicate Lead - Coordinates all agents, delegates tasks, and synthesizes findings into a structured betting card with a "Pick of the Game" and "Confidence Score (1-10)"

## Features

- **Flexible Query Options**: Ask about specific teams, players, or bet types
- **Multiple Input Methods**: Use command-line arguments or interactive prompts
- **Player-Specific Analysis**: Get insights on individual player performance and props
- **Bet Type Focus**: Target specific bet types (spread, moneyline, over/under, player props, etc.)
- **Custom Queries**: Use natural language queries for maximum flexibility
- **Reddit Insights**: Gather community sentiment and betting discussions from Reddit
- **Social Media Analysis**: Track public sentiment and trends from Twitter/X, Instagram, and TikTok

## Output

The analysis results are saved to `betting_card.md` in the project root directory.

## Troubleshooting

- **"ModuleNotFoundError"**: Run `pip3 install -r requirements.txt`
- **"API key not found"**: Make sure you've set the `OPENAI_API_KEY` environment variable
- **Import errors**: Verify all dependencies are installed: `pip3 install agno openai ddgs duckduckgo-search`

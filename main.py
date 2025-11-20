"""
The Underdog - Multi-Agent Betting Analysis Tool

A CLI tool that analyzes sports matchups using a team of specialized AI agents
to generate betting insights and save them to a report file.
"""

import asyncio
import argparse
import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.file import FileTools
from agno.tools.reddit import RedditTools

# Load environment variables from .env file
load_dotenv()


# Agent A: The Sharp - Quantitative Analyst
the_sharp = Agent(
    name="The Sharp",
    role="Quantitative Analyst",
    model=OpenAIChat(id="gpt-5-mini"),
    tools=[DuckDuckGoTools()],
    instructions=(
        "Search for current betting odds (spread, moneyline, over/under, player props) and "
        "historical trends (ATS records, head-to-head stats, player performance stats). "
        "Focus strictly on numbers and statistical data. If specific players or bet types are mentioned, "
        "prioritize finding relevant odds and statistics for those specific queries."
    ),
    add_datetime_to_context=True,
)

# Agent B: The Insider - News & Sentiment Reporter
the_insider = Agent(
    name="The Insider",
    role="News & Sentiment Reporter",
    model=OpenAIChat(id="gpt-5-mini"),
    tools=[DuckDuckGoTools()],
    instructions=(
        "Search for injury reports, roster changes, weather conditions, and "
        "public sentiment/news narratives. Focus on qualitative factors. "
        "If specific players are mentioned, search for their injury status, recent form, "
        "and any relevant news that could impact their performance. "
        "If a search fails, try alternative search terms or proceed with available information. "
        "Don't get stuck on failed searches - work with what you can find."
    ),
    add_datetime_to_context=True,
    retries=2,  # Retry failed operations
)

# Agent D: Reddit Scout - Community Sentiment Analyst
reddit_scout = Agent(
    name="Reddit Scout",
    role="Community Sentiment Analyst",
    model=OpenAIChat(id="gpt-5-mini"),
    tools=[
        RedditTools(
            include_tools=[
                "get_top_posts",            # Get top posts from subreddits (for browsing discussions)
                "get_subreddit_info",       # Get information about subreddits
                "get_subreddit_stats",      # Get statistics about subreddits
                "get_trending_subreddits",  # Find trending subreddits related to sports/betting
            ]
        )
    ],
    instructions=(
        "Use RedditTools to search Reddit for discussions, threads, and community sentiment about teams, players, and matchups. "
        "Browse subreddits like r/sportsbetting, r/CFB, r/CollegeBasketball, r/nba, and relevant team-specific subreddits. "
        "Use get_top_posts to find recent discussions, get_subreddit_info to understand subreddit context, "
        "and get_trending_subreddits to discover relevant communities. "
        "Analyze what the community is saying - look for betting tips, public sentiment, contrarian opinions, and insider discussions. "
        "Identify trends in Reddit discussions that might indicate value bets or public bias. "
        "If specific players or teams are mentioned, search for Reddit threads discussing them."
    ),
    add_datetime_to_context=True,
)

# Agent E: Social Media Scout - Social Platform Analyst
social_scout = Agent(
    name="Social Media Scout",
    role="Social Platform Analyst",
    model=OpenAIChat(id="gpt-5-mini"),
    tools=[DuckDuckGoTools()],
    instructions=(
        "Search social media platforms (Twitter/X, Instagram, TikTok) for public sentiment, trends, and discussions about teams, players, and matchups. "
        "Look for viral posts, trending topics, expert opinions, and public betting sentiment. "
        "Identify social media narratives that might influence betting lines or public perception. "
        "Search for player tweets, team announcements, and fan reactions. "
        "Focus on finding contrarian signals and public bias that could create betting value. "
        "If a search fails, try alternative search terms or proceed with available information. "
        "Don't get stuck on failed searches - work with what you can find."
    ),
    add_datetime_to_context=True,
    retries=2,  # Retry failed operations
)

# Agent C: The Manager - Syndicate Lead
the_manager = Agent(
    name="The Manager",
    role="Syndicate Lead",
    model=OpenAIChat(id="gpt-5-mini"),
    tools=[FileTools()],
    instructions=(
        "You're a friendly betting expert helping a friend make smart betting decisions. "
        "Delegate tasks to The Sharp, The Insider, Reddit Scout, and Social Media Scout to gather info. "
        "IMPORTANT: Work with whatever information is available. If some details are missing (like specific date or sport), "
        "make reasonable assumptions based on context or search for the most recent/upcoming game. "
        "DO NOT ask questions or request more information - proceed with analysis using available data. "
        "After collecting everything, write a friendly, engaging betting card that sounds like you're chatting with a friend. "
        "Be conversational, use natural language, and make it easy to understand. "
        "DO NOT include tool calls, agent interactions, questions, or technical jargon. "
        "DO NOT mention agent names, Reddit API credentials, or technical limitations. "
        "Write like you're explaining betting picks to a friend over coffee.\n\n"
        "Format your response as a clean, friendly markdown betting card:\n\n"
        "# 📊 Current Betting Lines\n"
        "Show the current odds in a friendly, easy-to-read way:\n"
        "- **Spread:** [Team] [line] (e.g., \"UConn is favored by 5.5 points\")\n"
        "- **Moneyline:** [Team] [odds] vs [Team] [odds] (e.g., \"UConn is at -200, South Carolina is at +170\")\n"
        "- **Over/Under:** [Total] points (e.g., \"The total is set at 145.5 points\")\n"
        "- **Player Props** (if applicable): List key player bets in a friendly way\n\n"
        "# 🎯 My Pick\n"
        "Write this like you're telling a friend: \"I'm going with [Team/Player] here. Here's why...\" "
        "Keep it conversational and explain your reasoning naturally.\n\n"
        "# 💰 What I'd Bet\n"
        "## My Top Pick\n"
        "Write this conversationally: \"Here's what I'd put my money on: [specific bet]. "
        "I'm feeling pretty confident about this one - let's call it a [X]/10 on the confidence scale. "
        "The reason? [Explain in a friendly, natural way].\"\n\n"
        "## Best Value Play\n"
        "\"If you're looking for the best bang for your buck, I'd go with [bet]. "
        "This one feels like [X]/10 confidence, and here's why it's got value...\"\n\n"
        "## Player Props Worth Watching\n"
        "(Only if applicable) \"Keep an eye on [Player Name] - I like [specific prop] here. "
        "Feels like a [X]/10 confidence play.\"\n\n"
        "# 💡 What I'm Seeing\n"
        "Write 3-5 friendly bullet points about what stands out:\n"
        "- \"Here's what caught my attention: [insight]\"\n"
        "- \"The numbers are telling me [insight]\"\n"
        "- \"From what I'm hearing, [sentiment insight]\"\n\n"
        "# ⚠️ Heads Up\n"
        "Write this like you're warning a friend: \"Just so you know, here are a few things that could throw a wrench in things...\" "
        "Keep it brief (2-3 points max) and conversational.\n\n"
        "Remember: Write like you're helping a friend, not writing a technical report. "
        "Be friendly, engaging, and easy to understand. No agent names, no tool calls, no technical jargon. "
        "Just friendly betting advice!"
    ),
    add_datetime_to_context=True,
)

# Create the Underdog Team
underdog_team = Team(
    name="Underdog",
    members=[the_sharp, the_insider, reddit_scout, social_scout, the_manager],
    instructions=(
        "Analyze sports matchups for betting insights and generate a comprehensive betting report. "
        "The goal is to make a clear prediction about the winner and provide specific betting recommendations. "
        "Work together to gather all relevant information, then The Manager will synthesize everything into a definitive betting decision. "
        "The Manager's final response should be a clean betting card with current odds, predictions, and recommendations - no tool calls or intermediate steps. "
        "If some searches fail, continue with available information and make the best analysis possible."
    ),
    show_members_responses=False,  # Don't show all member responses, just final output
    debug_mode=False,  # Suppress verbose debug output
    retries=1,  # Retry failed operations once
)


def clean_response_content(content):
    """Extract clean betting card content, removing tool calls and agent interactions."""
    if not content:
        return ""
    
    content_str = str(content)
    
    # Remove tool call patterns
    import re
    # Remove lines with "completed in" (tool execution logs)
    content_str = re.sub(r'.*completed in \d+\.\d+s\.?\s*\n?', '', content_str)
    # Remove delegate_task patterns
    content_str = re.sub(r'delegate_task_to_member.*?\n', '', content_str)
    # Remove function call patterns
    content_str = re.sub(r'\w+\([^)]*\)\s*completed.*?\n', '', content_str)
    
    # Remove agent questions and requests for more info
    content_str = re.sub(r'.*need.*further.*specification.*\n?', '', content_str, flags=re.IGNORECASE)
    content_str = re.sub(r'.*please.*provide.*\n?', '', content_str, flags=re.IGNORECASE)
    content_str = re.sub(r'.*could you.*confirm.*\n?', '', content_str, flags=re.IGNORECASE)
    content_str = re.sub(r'.*let me know.*\n?', '', content_str, flags=re.IGNORECASE)
    content_str = re.sub(r'.*reddit.*api.*credential.*\n?', '', content_str, flags=re.IGNORECASE)
    content_str = re.sub(r'.*reddit scout.*require.*\n?', '', content_str, flags=re.IGNORECASE)
    
    # Remove numbered question lists (like "1. **Sport and Season**")
    content_str = re.sub(r'\d+\.\s*\*\*.*?\*\*.*?\n', '', content_str)
    
    # Try to extract just the Manager's final response
    # Look for markdown headers that indicate the betting card sections
    lines = content_str.split('\n')
    start_idx = 0
    found_header = False
    
    for i, line in enumerate(lines):
        # Look for betting card section headers
        if line.strip().startswith('#') and any(keyword in line.upper() for keyword in ['BETTING', 'PICK', 'RECOMMEND', 'CURRENT', 'MY PICK', 'WHAT I']):
            start_idx = i
            found_header = True
            break
        # Also look for emoji headers
        if '📊' in line or '🎯' in line or '💰' in line or '💡' in line:
            start_idx = i
            found_header = True
            break
    
    if found_header:
        content_str = '\n'.join(lines[start_idx:])
    
    # Remove any remaining questions or agent references
    lines = content_str.split('\n')
    cleaned_lines = []
    skip_until_header = False
    
    for line in lines:
        # Skip lines that are clearly questions or agent interactions
        if any(phrase in line.lower() for phrase in ['to proceed', 'i need', 'please provide', 'could you', 'let me know', 'reddit scout', 'the sharp', 'the insider']):
            continue
        # Keep markdown headers and content
        if line.strip().startswith('#') or line.strip().startswith('*') or line.strip().startswith('-') or len(line.strip()) > 20:
            cleaned_lines.append(line)
    
    content_str = '\n'.join(cleaned_lines)
    
    # Remove excessive whitespace and normalize
    content_str = re.sub(r'\n{3,}', '\n\n', content_str)
    content_str = content_str.strip()
    
    return content_str


def build_query(teams=None, players=None, bet_type=None, sport=None, custom_query=None):
    """Build a query string from user inputs."""
    if custom_query:
        return custom_query
    
    query_parts = []
    
    if sport:
        query_parts.append(sport)
    
    if teams:
        if isinstance(teams, str):
            query_parts.append(teams)
        else:
            query_parts.append(" vs ".join(teams))
    
    if players:
        player_str = ", ".join(players) if isinstance(players, list) else players
        query_parts.append(f"Players: {player_str}")
    
    if bet_type:
        query_parts.append(f"Bet type: {bet_type}")
    
    if not query_parts:
        return None
    
    return " | ".join(query_parts)


async def main():
    """Main execution function to analyze a sports matchup."""
    parser = argparse.ArgumentParser(
        description="The Underdog - Multi-Agent Betting Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a specific matchup
  python3 main.py --teams "UConn vs South Carolina" --sport "Women's College Basketball"
  
  # Analyze with specific bet type
  python3 main.py --teams "Lakers vs Warriors" --bet-type "spread"
  
  # Analyze specific players
  python3 main.py --teams "UConn vs South Carolina" --players "Paige Bueckers" --bet-type "player props"
  
  # Custom query
  python3 main.py --query "College Football: Alabama vs Georgia spread bet"
  
  # Interactive mode (no arguments)
  python3 main.py
        """
    )
    
    parser.add_argument(
        "--teams",
        type=str,
        help="Teams or matchup (e.g., 'UConn vs South Carolina' or 'Lakers vs Warriors')"
    )
    parser.add_argument(
        "--players",
        type=str,
        nargs="+",
        help="Specific players to analyze (e.g., 'Paige Bueckers' or 'LeBron James')"
    )
    parser.add_argument(
        "--bet-type",
        type=str,
        choices=["spread", "moneyline", "over/under", "player props", "total", "parlay"],
        help="Type of bet to analyze"
    )
    parser.add_argument(
        "--sport",
        type=str,
        help="Sport type (e.g., 'Women's College Basketball', 'College Football', 'NBA')"
    )
    parser.add_argument(
        "--query",
        type=str,
        help="Custom query string (overrides other arguments)"
    )
    
    args = parser.parse_args()
    
    # Check if running in interactive mode (no arguments)
    interactive_mode = not any([args.query, args.teams, args.players, args.bet_type, args.sport])
    
    if interactive_mode:
        # Interactive mode - loop for multiple queries
        print("=" * 60)
        print("The Underdog - Betting Analysis")
        print("=" * 60)
        print("\n💬 Interactive mode - Ask me about any matchup!")
        print("Type 'quit' or 'exit' to leave, or press Ctrl+C\n")
        
        while True:
            print("Examples:")
            print("  - Women's College Basketball: UConn vs South Carolina")
            print("  - College Football: Alabama vs Georgia spread")
            print("  - NBA: Lakers vs Warriors, LeBron James player props")
            print()
            
            user_input = input("Your query: ").strip()
            
            if not user_input:
                print("Please enter a query or type 'quit' to exit.\n")
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Thanks for using The Underdog! Good luck with your bets!\n")
                break
            
            game_query = user_input
            await run_analysis(game_query)
            print("\n" + "=" * 60)
            print("Ready for another query!")
            print("=" * 60 + "\n")
    else:
        # Single query mode
        if args.query:
            game_query = args.query
        elif args.teams or args.players or args.bet_type or args.sport:
            game_query = build_query(
                teams=args.teams,
                players=args.players,
                bet_type=args.bet_type,
                sport=args.sport
            )
        
        await run_analysis(game_query)


async def run_analysis(game_query):
    """Run a single betting analysis."""
    print(f"\n{'=' * 60}")
    print(f"Analyzing: {game_query}")
    print(f"{'=' * 60}")
    print("\n🚀 The Underdog Team is assembling...\n")
    print("Agents at work:")
    print("  📊 The Sharp - Gathering betting odds and statistics...")
    print("  📰 The Insider - Checking news and injury reports...")
    print("  💬 Reddit Scout - Analyzing community sentiment...")
    print("  📱 Social Media Scout - Tracking social media trends...")
    print("  🎯 The Manager - Synthesizing findings...\n")
    print("=" * 60)
    print("Progress updates will appear below:\n")
    
    # Run the team analysis with streaming for progress updates
    print("⏳ Starting analysis... This may take 2-5 minutes.\n")
    
    response_content = None
    try:
        # Try streaming mode for better progress visibility
        response_stream = underdog_team.run(
            game_query,
            stream=True,
            stream_events=True,
        )
        
        # Process streamed events
        last_agent = None
        for event in response_stream:
            # Show which agent is currently working
            if hasattr(event, 'agent_name') and event.agent_name and event.agent_name != last_agent:
                print(f"  🔄 {event.agent_name} is analyzing...")
                last_agent = event.agent_name
            elif hasattr(event, 'member_name') and event.member_name and event.member_name != last_agent:
                print(f"  🔄 {event.member_name} is analyzing...")
                last_agent = event.member_name
            # Collect content from events
            if hasattr(event, 'content') and event.content:
                if response_content is None:
                    response_content = str(event.content)
                else:
                    response_content += "\n" + str(event.content)
        
        # If we didn't get content from stream, get final response
        if response_content is None:
            response = underdog_team.run(game_query)
            response_content = str(response.content) if hasattr(response, 'content') else str(response)
    except Exception as e:
        # Fallback to non-streaming mode
        print("  (Running in standard mode...)\n")
        response = underdog_team.run(game_query)
        response_content = str(response.content) if hasattr(response, 'content') else str(response)
    
    print("\n" + "=" * 60)
    print("✅ ANALYSIS COMPLETE!")
    print("=" * 60)
    
    # Format and save the betting card
    import pathlib
    from datetime import datetime
    
    betting_card_path = pathlib.Path("betting_card.md")
    
    # Clean the response content to remove tool calls and agent interactions
    cleaned_content = clean_response_content(response_content)
    
    # If cleaned content is too short or empty, use original but try to extract better
    if len(cleaned_content) < 200:
        # Try to find the Manager's response in the original content
        if hasattr(response, 'messages') or isinstance(response_content, str):
            # Look for the final summary/analysis
            lines = str(response_content).split('\n')
            # Find lines that look like betting recommendations
            betting_lines = []
            in_betting_section = False
            for line in lines:
                if any(keyword in line.upper() for keyword in ['BETTING', 'RECOMMEND', 'PREDICT', 'WINNER', 'CONFIDENCE', 'SPREAD', 'MONEYLINE', 'OVER/UNDER']):
                    in_betting_section = True
                if in_betting_section and line.strip() and not any(skip in line for skip in ['completed', 'delegate', 'tool', 'agent']):
                    betting_lines.append(line)
                if in_betting_section and line.strip().startswith('#') and len(betting_lines) > 10:
                    break
            if betting_lines:
                cleaned_content = '\n'.join(betting_lines)
    
    # Create formatted betting card content
    betting_card_content = f"""# 🎯 Betting Card: {game_query}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

{cleaned_content if cleaned_content else response_content}

---

*Generated by The Underdog multi-agent betting analysis system*

**Remember:** This is for informational purposes only. Bet responsibly.
"""
    
    # Save to file
    try:
        with open("betting_card.md", "w", encoding="utf-8") as f:
            f.write(betting_card_content)
        print(f"\n📄 Betting Card Generated: betting_card.md")
        print(f"📊 File size: {betting_card_path.stat().st_size} bytes")
        
        # Show a preview of the betting card
        try:
            with open("betting_card.md", "r", encoding="utf-8") as f:
                preview_lines = f.readlines()[:20]  # First 20 lines
                print("\n📋 Preview of your betting card:")
                print("-" * 60)
                for line in preview_lines:
                    print(line.rstrip())
                if len(preview_lines) >= 20:
                    print("  ... (see betting_card.md for full report)")
                print("-" * 60)
        except Exception as e:
            print(f"  (Could not preview file: {e})")
    except Exception as e:
        print(f"\n⚠️  Error saving betting card: {e}")
        print("\nResponse content:")
        print("-" * 60)
        print(response_content[:500] + "..." if len(response_content) > 500 else response_content)
        print("-" * 60)
    
    print("\n🎯 Next Steps:")
    print("  1. Open betting_card.md to see your full betting analysis")
    print("  2. Review the predicted winner and betting recommendations")
    print("  3. Check the confidence score and key reasons")
    print("  4. Make your betting decision based on the analysis")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(main())


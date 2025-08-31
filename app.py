import streamlit as st
from utils import fetch_live_scores, fetch_recent_matches, fetch_upcoming_matches, format_match_info

# Streamlit session setup
if 'messages' not in st.session_state:
    st.session_state.messages = []

user_input = st.text_input("You:", "")

if user_input:
    bot_response = ""
    user_input_lower = user_input.lower()

    # 1️⃣ Live scores
    if "live" in user_input_lower or "score" in user_input_lower:
        live_matches = fetch_live_scores()
        if live_matches:
            lines = []
            for match in live_matches:
                info = format_match_info(match)
                line = f"{info['home']} {info['home_goals']} - {info['away_goals']} {info['away']}"
                if info['scorers']:
                    line += "\nGoals: " + ", ".join(info['scorers'])
                lines.append(line)
            bot_response = "\n\n".join(lines)
        else:
            recent_matches = fetch_recent_matches()
            if recent_matches:
                lines = []
                for match in recent_matches[:5]:
                    info = format_match_info(match)
                    line = f"{info['home']} {info['home_goals']} - {info['away_goals']} {info['away']}"
                    if info['scorers']:
                        line += "\nGoals: " + ", ".join(info['scorers'])
                    lines.append(line)
                bot_response = "🏆 Recent Matches:\n\n" + "\n\n".join(lines)
            else:
                bot_response = "No recent matches found."

    # 2️⃣ Upcoming matches
    elif "upcoming" in user_input_lower or "fixtures" in user_input_lower:
        upcoming = fetch_upcoming_matches()
        if upcoming:
            lines = []
            for match in upcoming:
                home = match["homeTeam"]["name"]
                away = match["awayTeam"]["name"]
                date = match["utcDate"][:16].replace("T", " ")
                lines.append(f"{home} vs {away} | {date} UTC")
            bot_response = "\n".join(lines)
        else:
            bot_response = "No upcoming matches found."

    # 3️⃣ Team-specific queries
    elif any(team in user_input_lower for team in ["liverpool", "arsenal", "chelsea"]):
        team_matches = []
        live_matches = fetch_live_scores()

        # Check live matches first
        for match in live_matches:
            info = format_match_info(match)
            if any(team in user_input_lower for team in [info["home"].lower(), info["away"].lower()]):
                line = f"{info['home']} {info['home_goals']} - {info['away_goals']} {info['away']}"
                if info['scorers']:
                    line += "\nGoals: " + ", ".join(info['scorers'])
                team_matches.append(line)

        # Check recent finished matches if no live match found
        if not team_matches:
            recent_matches = fetch_recent_matches()
            for match in recent_matches:
                info = format_match_info(match)
                if any(team in user_input_lower for team in [info["home"].lower(), info["away"].lower()]):
                    line = f"{info['home']} {info['home_goals']} - {info['away_goals']} {info['away']}"
                    if info['scorers']:
                        line += "\nGoals: " + ", ".join(info['scorers'])
                    team_matches.append(line)

        bot_response = "\n\n".join(team_matches) if team_matches else f"No recent or live matches found for that team."

    # 4️⃣ Default response
    else:
        bot_response = "I can tell you live scores, upcoming games, and goal scorers."

    # Save conversation
    st.session_state.messages.append({"user": user_input, "bot": bot_response})

# Display conversation
for msg in st.session_state.messages:
    st.write(f"**You:** {msg['user']}")
    st.write(f"**Bot:** {msg['bot']}")
    st.write("---")

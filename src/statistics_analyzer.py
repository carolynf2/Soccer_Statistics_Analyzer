import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
from .database_manager import DatabaseManager

logger = logging.getLogger(__name__)

class StatisticsAnalyzer:
    """Advanced statistics analyzer for soccer data"""
    
    def __init__(self, db_manager: DatabaseManager = None):
        self.db = db_manager or DatabaseManager()
    
    # Player Analysis
    def analyze_player_performance(self, player_id: int, season_id: int = None) -> Dict:
        """Comprehensive player performance analysis"""
        player_info = self.db.get_player_by_id(player_id)
        if player_info.empty:
            return {"error": "Player not found"}
        
        player_name = f"{player_info.iloc[0]['first_name']} {player_info.iloc[0]['last_name']}"
        position = player_info.iloc[0]['position']
        team_name = player_info.iloc[0]['team_name']
        
        # Get player match stats
        match_stats = self.db.get_player_match_stats(player_id=player_id)
        if season_id:
            # Filter by season - need to join with matches table
            seasons_df = self.db.get_seasons()
            if not seasons_df[seasons_df['season_id'] == season_id].empty:
                season_matches = self.db.get_matches(season_id=season_id)
                match_ids = season_matches['match_id'].tolist()
                match_stats = match_stats[match_stats['match_id'].isin(match_ids)]
        
        if match_stats.empty:
            return {"error": "No match data found for player"}
        
        # Basic statistics
        total_matches = len(match_stats)
        total_minutes = match_stats['minutes_played'].sum()
        total_goals = match_stats['goals'].sum()
        total_assists = match_stats['assists'].sum()
        
        # Performance metrics
        goals_per_match = total_goals / total_matches if total_matches > 0 else 0
        assists_per_match = total_assists / total_matches if total_matches > 0 else 0
        minutes_per_goal = total_minutes / total_goals if total_goals > 0 else 0
        
        # Shooting statistics
        total_shots = match_stats['shots'].sum()
        shots_on_target = match_stats['shots_on_target'].sum()
        shooting_accuracy = (shots_on_target / total_shots * 100) if total_shots > 0 else 0
        conversion_rate = (total_goals / total_shots * 100) if total_shots > 0 else 0
        
        # Passing statistics
        total_passes = match_stats['passes'].sum()
        completed_passes = match_stats['passes_completed'].sum()
        pass_accuracy = (completed_passes / total_passes * 100) if total_passes > 0 else 0
        
        # Defensive statistics
        total_tackles = match_stats['tackles'].sum()
        tackles_won = match_stats['tackles_won'].sum()
        tackle_success_rate = (tackles_won / total_tackles * 100) if total_tackles > 0 else 0
        interceptions = match_stats['interceptions'].sum()
        clearances = match_stats['clearances'].sum()
        
        # Disciplinary record
        yellow_cards = match_stats['yellow_cards'].sum()
        red_cards = match_stats['red_cards'].sum()
        fouls_committed = match_stats['fouls_committed'].sum()
        fouls_suffered = match_stats['fouls_suffered'].sum()
        
        # Physical statistics
        avg_distance = match_stats['distance_covered_km'].mean()
        max_speed = match_stats['top_speed_kmh'].max()
        
        # Form analysis (last 5 matches)
        recent_matches = match_stats.head(5)
        recent_goals = recent_matches['goals'].sum()
        recent_assists = recent_matches['assists'].sum()
        recent_form = self._calculate_form_score(recent_matches)
        
        return {
            "player_info": {
                "name": player_name,
                "position": position,
                "team": team_name
            },
            "basic_stats": {
                "matches_played": total_matches,
                "total_minutes": total_minutes,
                "goals": total_goals,
                "assists": total_assists,
                "goals_per_match": round(goals_per_match, 2),
                "assists_per_match": round(assists_per_match, 2),
                "minutes_per_goal": round(minutes_per_goal, 1) if minutes_per_goal > 0 else 0
            },
            "shooting": {
                "total_shots": total_shots,
                "shots_on_target": shots_on_target,
                "shooting_accuracy": round(shooting_accuracy, 1),
                "conversion_rate": round(conversion_rate, 1)
            },
            "passing": {
                "total_passes": total_passes,
                "completed_passes": completed_passes,
                "pass_accuracy": round(pass_accuracy, 1)
            },
            "defending": {
                "tackles": total_tackles,
                "tackles_won": tackles_won,
                "tackle_success_rate": round(tackle_success_rate, 1),
                "interceptions": interceptions,
                "clearances": clearances
            },
            "discipline": {
                "yellow_cards": yellow_cards,
                "red_cards": red_cards,
                "fouls_committed": fouls_committed,
                "fouls_suffered": fouls_suffered
            },
            "physical": {
                "avg_distance_km": round(avg_distance, 2) if pd.notna(avg_distance) else 0,
                "max_speed_kmh": round(max_speed, 1) if pd.notna(max_speed) else 0
            },
            "recent_form": {
                "last_5_goals": recent_goals,
                "last_5_assists": recent_assists,
                "form_score": round(recent_form, 2)
            }
        }
    
    def _calculate_form_score(self, matches_df: pd.DataFrame) -> float:
        """Calculate a form score based on recent performances"""
        if matches_df.empty:
            return 0.0
        
        # Weight different stats for form calculation
        goals_weight = 3.0
        assists_weight = 2.0
        shots_weight = 0.5
        passes_weight = 0.1
        tackles_weight = 0.3
        
        total_score = 0.0
        for _, match in matches_df.iterrows():
            match_score = (
                match['goals'] * goals_weight +
                match['assists'] * assists_weight +
                match['shots_on_target'] * shots_weight +
                (match['passes_completed'] / max(match['passes'], 1)) * passes_weight +
                (match['tackles_won'] / max(match['tackles'], 1)) * tackles_weight
            )
            total_score += match_score
        
        return total_score / len(matches_df)
    
    def compare_players(self, player_ids: List[int], season_id: int = None) -> Dict:
        """Compare multiple players' statistics"""
        comparisons = []
        
        for player_id in player_ids:
            analysis = self.analyze_player_performance(player_id, season_id)
            if "error" not in analysis:
                comparisons.append({
                    "player_id": player_id,
                    "analysis": analysis
                })
        
        if len(comparisons) < 2:
            return {"error": "Need at least 2 valid players for comparison"}
        
        # Create comparison metrics
        comparison_data = []
        for comp in comparisons:
            player_data = {
                "name": comp["analysis"]["player_info"]["name"],
                "position": comp["analysis"]["player_info"]["position"],
                "team": comp["analysis"]["player_info"]["team"],
                "matches": comp["analysis"]["basic_stats"]["matches_played"],
                "goals": comp["analysis"]["basic_stats"]["goals"],
                "assists": comp["analysis"]["basic_stats"]["assists"],
                "goals_per_match": comp["analysis"]["basic_stats"]["goals_per_match"],
                "assists_per_match": comp["analysis"]["basic_stats"]["assists_per_match"],
                "pass_accuracy": comp["analysis"]["passing"]["pass_accuracy"],
                "shooting_accuracy": comp["analysis"]["shooting"]["shooting_accuracy"],
                "form_score": comp["analysis"]["recent_form"]["form_score"]
            }
            comparison_data.append(player_data)
        
        return {
            "comparison_data": comparison_data,
            "summary": self._generate_comparison_summary(comparison_data)
        }
    
    def _generate_comparison_summary(self, comparison_data: List[Dict]) -> Dict:
        """Generate summary statistics for player comparison"""
        if not comparison_data:
            return {}
        
        # Find best performers in key categories
        best_goalscorer = max(comparison_data, key=lambda x: x['goals'])
        best_assist_provider = max(comparison_data, key=lambda x: x['assists'])
        best_form = max(comparison_data, key=lambda x: x['form_score'])
        most_accurate_passer = max(comparison_data, key=lambda x: x['pass_accuracy'])
        
        return {
            "best_goalscorer": best_goalscorer['name'],
            "best_assist_provider": best_assist_provider['name'],
            "best_current_form": best_form['name'],
            "most_accurate_passer": most_accurate_passer['name']
        }
    
    # Team Analysis
    def analyze_team_performance(self, team_id: int, season_id: int = None) -> Dict:
        """Comprehensive team performance analysis"""
        team_info = self.db.get_team_by_id(team_id)
        if team_info.empty:
            return {"error": "Team not found"}
        
        team_name = team_info.iloc[0]['team_name']
        
        # Get team season stats
        team_stats = self.db.get_team_season_stats(season_id=season_id)
        team_data = team_stats[team_stats['team_name'] == team_name]
        
        if team_data.empty:
            return {"error": "No season data found for team"}
        
        team_record = team_data.iloc[0]
        
        # Get match-by-match performance
        matches = self.db.get_matches(season_id=season_id, team_id=team_id)
        team_match_stats = self.db.get_team_match_stats(team_id=team_id, season_id=season_id)
        
        # Calculate additional metrics
        win_percentage = (team_record['wins'] / team_record['matches_played'] * 100) if team_record['matches_played'] > 0 else 0
        points_per_match = team_record['points'] / team_record['matches_played'] if team_record['matches_played'] > 0 else 0
        
        # Home vs Away performance
        home_away_stats = self._analyze_home_away_performance(matches, team_id)
        
        # Recent form (last 5 matches)
        recent_matches = matches.head(5)
        recent_form = self._calculate_team_form(recent_matches, team_id)
        
        # Attack and defense analysis
        attack_defense = self._analyze_attack_defense(team_match_stats)
        
        return {
            "team_info": {
                "name": team_name,
                "league": team_info.iloc[0]['league'],
                "stadium": team_info.iloc[0]['stadium']
            },
            "league_position": {
                "matches_played": int(team_record['matches_played']),
                "wins": int(team_record['wins']),
                "draws": int(team_record['draws']),
                "losses": int(team_record['losses']),
                "goals_for": int(team_record['goals_for']),
                "goals_against": int(team_record['goals_against']),
                "goal_difference": int(team_record['goal_difference']),
                "points": int(team_record['points']),
                "win_percentage": round(win_percentage, 1),
                "points_per_match": round(points_per_match, 2)
            },
            "home_away": home_away_stats,
            "recent_form": recent_form,
            "attack_defense": attack_defense,
            "possession_stats": {
                "avg_possession": round(team_record['avg_possession'], 1),
                "total_shots": int(team_record['total_shots']),
                "shots_on_target": int(team_record['total_shots_on_target']),
                "pass_accuracy": round(team_record['avg_pass_accuracy'], 1)
            }
        }
    
    def _analyze_home_away_performance(self, matches: pd.DataFrame, team_id: int) -> Dict:
        """Analyze home vs away performance"""
        if matches.empty:
            return {"home": {}, "away": {}}
        
        home_matches = matches[matches['home_team_id'] == team_id]
        away_matches = matches[matches['away_team_id'] == team_id]
        
        def calculate_record(df, is_home=True):
            if df.empty:
                return {"matches": 0, "wins": 0, "draws": 0, "losses": 0, 
                       "goals_for": 0, "goals_against": 0}
            
            if is_home:
                wins = len(df[df['home_score'] > df['away_score']])
                draws = len(df[df['home_score'] == df['away_score']])
                losses = len(df[df['home_score'] < df['away_score']])
                goals_for = df['home_score'].sum()
                goals_against = df['away_score'].sum()
            else:
                wins = len(df[df['away_score'] > df['home_score']])
                draws = len(df[df['away_score'] == df['home_score']])
                losses = len(df[df['away_score'] < df['home_score']])
                goals_for = df['away_score'].sum()
                goals_against = df['home_score'].sum()
            
            return {
                "matches": len(df),
                "wins": wins,
                "draws": draws,
                "losses": losses,
                "goals_for": int(goals_for),
                "goals_against": int(goals_against),
                "points": wins * 3 + draws
            }
        
        home_record = calculate_record(home_matches, True)
        away_record = calculate_record(away_matches, False)
        
        return {"home": home_record, "away": away_record}
    
    def _calculate_team_form(self, recent_matches: pd.DataFrame, team_id: int) -> Dict:
        """Calculate recent form for a team"""
        if recent_matches.empty:
            return {"results": [], "points": 0, "form_string": ""}
        
        results = []
        total_points = 0
        
        for _, match in recent_matches.iterrows():
            if match['home_team_id'] == team_id:
                if match['home_score'] > match['away_score']:
                    results.append('W')
                    total_points += 3
                elif match['home_score'] == match['away_score']:
                    results.append('D')
                    total_points += 1
                else:
                    results.append('L')
            else:
                if match['away_score'] > match['home_score']:
                    results.append('W')
                    total_points += 3
                elif match['away_score'] == match['home_score']:
                    results.append('D')
                    total_points += 1
                else:
                    results.append('L')
        
        return {
            "results": results,
            "points": total_points,
            "form_string": ''.join(results),
            "matches": len(results)
        }
    
    def _analyze_attack_defense(self, team_match_stats: pd.DataFrame) -> Dict:
        """Analyze attacking and defensive statistics"""
        if team_match_stats.empty:
            return {"attack": {}, "defense": {}}
        
        # Attacking stats
        avg_shots = team_match_stats['total_shots'].mean()
        avg_shots_on_target = team_match_stats['shots_on_target'].mean()
        shot_accuracy = (team_match_stats['shots_on_target'].sum() / 
                        team_match_stats['total_shots'].sum() * 100) if team_match_stats['total_shots'].sum() > 0 else 0
        
        # Defensive stats
        avg_saves = team_match_stats['saves'].mean()
        avg_tackles = team_match_stats['tackles'].mean()
        avg_interceptions = team_match_stats['interceptions'].mean()
        avg_clearances = team_match_stats['clearances'].mean()
        
        return {
            "attack": {
                "avg_shots_per_match": round(avg_shots, 1),
                "avg_shots_on_target": round(avg_shots_on_target, 1),
                "shot_accuracy": round(shot_accuracy, 1),
                "avg_corners": round(team_match_stats['corners'].mean(), 1)
            },
            "defense": {
                "avg_saves": round(avg_saves, 1),
                "avg_tackles": round(avg_tackles, 1),
                "avg_interceptions": round(avg_interceptions, 1),
                "avg_clearances": round(avg_clearances, 1)
            }
        }
    
    # Match Analysis
    def analyze_match(self, match_id: int) -> Dict:
        """Comprehensive match analysis"""
        match_details = self.db.get_match_details(match_id)
        if match_details.empty:
            return {"error": "Match not found"}
        
        match = match_details.iloc[0]
        
        # Get match events
        events = self.db.get_match_events(match_id=match_id)
        
        # Get player stats for the match
        player_stats = self.db.get_player_match_stats(match_id=match_id)
        
        # Get team stats for the match
        team_stats = self.db.get_team_match_stats(match_id=match_id)
        
        # Basic match info
        match_info = {
            "date": match['match_date'],
            "home_team": match['home_team_name'],
            "away_team": match['away_team_name'],
            "score": f"{match['home_score']}-{match['away_score']}",
            "stadium": match['stadium'],
            "attendance": int(match['attendance']) if pd.notna(match['attendance']) else 0,
            "referee": match['referee'],
            "weather": match['weather_conditions']
        }
        
        # Match events analysis
        events_analysis = self._analyze_match_events(events)
        
        # Player performance analysis
        player_analysis = self._analyze_match_players(player_stats)
        
        # Team statistics comparison
        team_comparison = self._analyze_match_teams(team_stats)
        
        return {
            "match_info": match_info,
            "events": events_analysis,
            "player_performance": player_analysis,
            "team_comparison": team_comparison
        }
    
    def _analyze_match_events(self, events: pd.DataFrame) -> Dict:
        """Analyze match events"""
        if events.empty:
            return {"timeline": [], "summary": {}}
        
        # Create timeline
        timeline = []
        for _, event in events.iterrows():
            timeline.append({
                "minute": int(event['minute']),
                "type": event['event_type'],
                "player": f"{event['first_name']} {event['last_name']}",
                "team": event['team_name'],
                "description": event['description']
            })
        
        # Event summary
        event_counts = events['event_type'].value_counts()
        summary = {
            "total_events": len(events),
            "goals": event_counts.get('goal', 0),
            "yellow_cards": event_counts.get('yellow_card', 0),
            "red_cards": event_counts.get('red_card', 0),
            "substitutions": event_counts.get('substitution', 0)
        }
        
        return {"timeline": timeline, "summary": summary}
    
    def _analyze_match_players(self, player_stats: pd.DataFrame) -> Dict:
        """Analyze player performances in match"""
        if player_stats.empty:
            return {"top_performers": [], "team_stats": {}}
        
        # Find top performers
        top_scorers = player_stats[player_stats['goals'] > 0].nlargest(3, 'goals')
        top_assisters = player_stats[player_stats['assists'] > 0].nlargest(3, 'assists')
        
        top_performers = {
            "scorers": [
                {
                    "name": f"{row['first_name']} {row['last_name']}",
                    "team": row['team_name'],
                    "goals": int(row['goals'])
                }
                for _, row in top_scorers.iterrows()
            ],
            "assisters": [
                {
                    "name": f"{row['first_name']} {row['last_name']}",
                    "team": row['team_name'],
                    "assists": int(row['assists'])
                }
                for _, row in top_assisters.iterrows()
            ]
        }
        
        return {"top_performers": top_performers}
    
    def _analyze_match_teams(self, team_stats: pd.DataFrame) -> Dict:
        """Compare team statistics for the match"""
        if len(team_stats) < 2:
            return {}
        
        home_stats = team_stats[team_stats['is_home_team'] == 1].iloc[0]
        away_stats = team_stats[team_stats['is_home_team'] == 0].iloc[0]
        
        comparison = {
            "possession": {
                "home": round(home_stats['possession_percentage'], 1),
                "away": round(away_stats['possession_percentage'], 1)
            },
            "shots": {
                "home": int(home_stats['total_shots']),
                "away": int(away_stats['total_shots'])
            },
            "shots_on_target": {
                "home": int(home_stats['shots_on_target']),
                "away": int(away_stats['shots_on_target'])
            },
            "pass_accuracy": {
                "home": round(home_stats['pass_accuracy'], 1),
                "away": round(away_stats['pass_accuracy'], 1)
            },
            "fouls": {
                "home": int(home_stats['fouls']),
                "away": int(away_stats['fouls'])
            },
            "corners": {
                "home": int(home_stats['corners']),
                "away": int(away_stats['corners'])
            }
        }
        
        return comparison
    
    # League Analysis
    def get_league_insights(self, season_id: int) -> Dict:
        """Get comprehensive league insights"""
        # League table
        league_table = self.db.get_league_table(season_id)
        
        # Top scorers
        top_scorers = self.db.get_top_scorers(season_id=season_id, limit=10)
        
        # Get all teams for this season
        teams_stats = self.db.get_team_season_stats(season_id=season_id)
        
        if teams_stats.empty:
            return {"error": "No data found for season"}
        
        # League statistics
        total_goals = teams_stats['goals_for'].sum()
        total_matches = teams_stats['matches_played'].sum() // 2  # Divide by 2 as each match is counted twice
        avg_goals_per_match = total_goals / total_matches if total_matches > 0 else 0
        
        # Find interesting insights
        highest_scoring_team = teams_stats.loc[teams_stats['goals_for'].idxmax()]
        best_defense = teams_stats.loc[teams_stats['goals_against'].idxmin()]
        most_disciplined = teams_stats.loc[teams_stats.get('yellow_cards', pd.Series([0])).idxmin()] if 'yellow_cards' in teams_stats.columns else None
        
        return {
            "league_table": league_table.to_dict('records') if not league_table.empty else [],
            "top_scorers": top_scorers.to_dict('records') if not top_scorers.empty else [],
            "league_stats": {
                "total_goals": int(total_goals),
                "total_matches": int(total_matches),
                "avg_goals_per_match": round(avg_goals_per_match, 2)
            },
            "insights": {
                "highest_scoring_team": highest_scoring_team['team_name'] if not teams_stats.empty else None,
                "best_defense": best_defense['team_name'] if not teams_stats.empty else None,
                "goals_scored_leader": int(highest_scoring_team['goals_for']) if not teams_stats.empty else 0,
                "fewest_goals_conceded": int(best_defense['goals_against']) if not teams_stats.empty else 0
            }
        }
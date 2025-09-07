import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List, Optional, Tuple
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class SoccerVisualizer:
    """Creates visualizations for soccer statistics"""
    
    def __init__(self, style='seaborn-v0_8', figsize=(12, 8)):
        self.style = style
        self.figsize = figsize
        self.output_dir = Path("outputs/visualizations")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set style
        plt.style.use('default')  # Use default style as seaborn-v0_8 might not be available
        sns.set_palette("husl")
        
        # Color schemes
        self.team_colors = {
            'Manchester United': '#DA020E',
            'Manchester City': '#6CABDD',
            'Liverpool': '#C8102E',
            'Chelsea': '#034694',
            'Arsenal': '#EF0107',
            'Tottenham Hotspur': '#132257',
            'default': '#1f77b4'
        }
    
    def plot_player_performance_radar(self, player_analysis: Dict, save_path: str = None) -> str:
        """Create radar chart for player performance"""
        if "error" in player_analysis:
            logger.error(f"Cannot create radar chart: {player_analysis['error']}")
            return None
        
        # Extract key metrics for radar chart
        stats = player_analysis['basic_stats']
        shooting = player_analysis['shooting']
        passing = player_analysis['passing']
        defending = player_analysis['defending']
        
        # Normalize stats to 0-100 scale
        categories = ['Goals/Match', 'Assists/Match', 'Shot Acc.', 'Pass Acc.', 'Tackle Rate']
        values = [
            min(stats['goals_per_match'] * 20, 100),  # Scale goals per match
            min(stats['assists_per_match'] * 20, 100),  # Scale assists per match
            shooting['shooting_accuracy'],
            passing['pass_accuracy'],
            defending['tackle_success_rate']
        ]
        
        # Create plotly radar chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name=player_analysis['player_info']['name'],
            line_color='rgb(50, 171, 96)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title=f"Performance Radar - {player_analysis['player_info']['name']}"
        )
        
        if save_path:
            fig.write_html(save_path)
            return save_path
        else:
            save_path = self.output_dir / f"player_radar_{player_analysis['player_info']['name'].replace(' ', '_')}.html"
            fig.write_html(save_path)
            return str(save_path)
    
    def plot_team_form_chart(self, team_analysis: Dict, save_path: str = None) -> str:
        """Create team form visualization"""
        if "error" in team_analysis:
            logger.error(f"Cannot create form chart: {team_analysis['error']}")
            return None
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize)
        
        # Home vs Away performance
        home_stats = team_analysis['home_away']['home']
        away_stats = team_analysis['home_away']['away']
        
        categories = ['Wins', 'Draws', 'Losses']
        home_values = [home_stats['wins'], home_stats['draws'], home_stats['losses']]
        away_values = [away_stats['wins'], away_stats['draws'], away_stats['losses']]
        
        x = np.arange(len(categories))
        width = 0.35
        
        ax1.bar(x - width/2, home_values, width, label='Home', color='skyblue')
        ax1.bar(x + width/2, away_values, width, label='Away', color='lightcoral')
        
        ax1.set_xlabel('Result')
        ax1.set_ylabel('Number of Matches')
        ax1.set_title(f'{team_analysis["team_info"]["name"]} - Home vs Away Performance')
        ax1.set_xticks(x)
        ax1.set_xticklabels(categories)
        ax1.legend()
        
        # Goals for vs against
        position_stats = team_analysis['league_position']
        ax2.bar(['Goals For', 'Goals Against'], 
               [position_stats['goals_for'], position_stats['goals_against']], 
               color=['green', 'red'], alpha=0.7)
        ax2.set_ylabel('Goals')
        ax2.set_title('Goals For vs Goals Against')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            save_path = self.output_dir / f"team_form_{team_analysis['team_info']['name'].replace(' ', '_')}.png"
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
        return str(save_path)
    
    def plot_league_table(self, league_data: Dict, save_path: str = None) -> str:
        """Create league table visualization"""
        if "error" in league_data or not league_data.get('league_table'):
            logger.error("Cannot create league table visualization")
            return None
        
        df = pd.DataFrame(league_data['league_table'])
        
        # Create interactive plotly table
        fig = go.Figure(data=[go.Table(
            header=dict(
                values=['Pos', 'Team', 'MP', 'W', 'D', 'L', 'GF', 'GA', 'GD', 'Pts'],
                fill_color='paleturquoise',
                align='center',
                font=dict(size=12, color='black')
            ),
            cells=dict(
                values=[
                    df['position'],
                    df['team_name'],
                    df['matches_played'],
                    df['wins'],
                    df['draws'],
                    df['losses'],
                    df['goals_for'],
                    df['goals_against'],
                    df['goal_difference'],
                    df['points']
                ],
                fill_color=[
                    ['lightgray' if i % 2 == 0 else 'white' for i in range(len(df))]
                ] * 10,
                align='center',
                font=dict(size=11)
            )
        )])
        
        fig.update_layout(
            title="League Table",
            height=600
        )
        
        if save_path:
            fig.write_html(save_path)
        else:
            save_path = self.output_dir / "league_table.html"
            fig.write_html(save_path)
        
        return str(save_path)
    
    def plot_top_scorers(self, league_data: Dict, save_path: str = None) -> str:
        """Create top scorers visualization"""
        if "error" in league_data or not league_data.get('top_scorers'):
            logger.error("Cannot create top scorers visualization")
            return None
        
        df = pd.DataFrame(league_data['top_scorers'])
        
        if df.empty:
            logger.warning("No top scorers data available")
            return None
        
        # Create horizontal bar chart
        fig, ax = plt.subplots(figsize=self.figsize)
        
        # Sort by goals and take top 10
        df_sorted = df.head(10).sort_values('total_goals')
        
        bars = ax.barh(df_sorted['first_name'] + ' ' + df_sorted['last_name'], 
                      df_sorted['total_goals'], 
                      color=plt.cm.viridis(np.linspace(0, 1, len(df_sorted))))
        
        ax.set_xlabel('Goals')
        ax.set_title('Top Scorers')
        ax.grid(axis='x', alpha=0.3)
        
        # Add value labels on bars
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 0.1, bar.get_y() + bar.get_height()/2, 
                   f'{int(width)}', ha='left', va='center')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            save_path = self.output_dir / "top_scorers.png"
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
        return str(save_path)
    
    def plot_match_timeline(self, match_analysis: Dict, save_path: str = None) -> str:
        """Create match timeline visualization"""
        if "error" in match_analysis:
            logger.error(f"Cannot create match timeline: {match_analysis['error']}")
            return None
        
        events = match_analysis['events']['timeline']
        if not events:
            logger.warning("No events data for match timeline")
            return None
        
        # Create timeline plot
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Event types and colors
        event_colors = {
            'goal': 'red',
            'yellow_card': 'yellow',
            'red_card': 'darkred',
            'substitution': 'blue',
            'assist': 'green'
        }
        
        # Plot events
        for i, event in enumerate(events):
            minute = event['minute']
            event_type = event['type']
            color = event_colors.get(event_type, 'gray')
            
            ax.scatter(minute, i, c=color, s=100, alpha=0.7)
            ax.annotate(f"{event['player']} ({event['type']})", 
                       (minute, i), 
                       xytext=(5, 0), 
                       textcoords='offset points',
                       fontsize=8,
                       ha='left')
        
        ax.set_xlabel('Match Time (minutes)')
        ax.set_ylabel('Events')
        ax.set_title(f"Match Timeline - {match_analysis['match_info']['home_team']} vs {match_analysis['match_info']['away_team']}")
        ax.grid(True, alpha=0.3)
        ax.set_xlim(0, 95)
        
        # Add legend
        legend_elements = [plt.Line2D([0], [0], marker='o', color='w', 
                                     markerfacecolor=color, markersize=10, label=event_type.title())
                          for event_type, color in event_colors.items()]
        ax.legend(handles=legend_elements, loc='upper right')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            home_team = match_analysis['match_info']['home_team'].replace(' ', '_')
            away_team = match_analysis['match_info']['away_team'].replace(' ', '_')
            save_path = self.output_dir / f"match_timeline_{home_team}_vs_{away_team}.png"
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
        return str(save_path)
    
    def plot_team_comparison_stats(self, match_analysis: Dict, save_path: str = None) -> str:
        """Create team comparison visualization for a match"""
        if "error" in match_analysis or not match_analysis.get('team_comparison'):
            logger.error("Cannot create team comparison visualization")
            return None
        
        comparison = match_analysis['team_comparison']
        home_team = match_analysis['match_info']['home_team']
        away_team = match_analysis['match_info']['away_team']
        
        # Create subplot for different stats
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Possession
        possession_data = [comparison['possession']['home'], comparison['possession']['away']]
        ax1.pie(possession_data, labels=[home_team, away_team], autopct='%1.1f%%', 
               colors=['skyblue', 'lightcoral'])
        ax1.set_title('Possession %')
        
        # Shots comparison
        categories = ['Total Shots', 'Shots on Target']
        home_shots = [comparison['shots']['home'], comparison['shots_on_target']['home']]
        away_shots = [comparison['shots']['away'], comparison['shots_on_target']['away']]
        
        x = np.arange(len(categories))
        width = 0.35
        
        ax2.bar(x - width/2, home_shots, width, label=home_team, color='skyblue')
        ax2.bar(x + width/2, away_shots, width, label=away_team, color='lightcoral')
        ax2.set_xlabel('Shot Types')
        ax2.set_ylabel('Number of Shots')
        ax2.set_title('Shots Comparison')
        ax2.set_xticks(x)
        ax2.set_xticklabels(categories)
        ax2.legend()
        
        # Pass accuracy
        pass_acc_data = [comparison['pass_accuracy']['home'], comparison['pass_accuracy']['away']]
        ax3.bar([home_team, away_team], pass_acc_data, 
               color=['skyblue', 'lightcoral'])
        ax3.set_ylabel('Pass Accuracy %')
        ax3.set_title('Pass Accuracy')
        ax3.set_ylim(0, 100)
        
        # Fouls and corners
        fouls_data = [comparison['fouls']['home'], comparison['fouls']['away']]
        corners_data = [comparison['corners']['home'], comparison['corners']['away']]
        
        x = np.arange(2)
        width = 0.35
        
        ax4.bar(x - width/2, fouls_data, width, label='Fouls', color='red', alpha=0.7)
        ax4.bar(x + width/2, corners_data, width, label='Corners', color='green', alpha=0.7)
        ax4.set_xlabel('Teams')
        ax4.set_ylabel('Count')
        ax4.set_title('Fouls vs Corners')
        ax4.set_xticks(x)
        ax4.set_xticklabels([home_team, away_team])
        ax4.legend()
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            home_team_clean = home_team.replace(' ', '_')
            away_team_clean = away_team.replace(' ', '_')
            save_path = self.output_dir / f"team_comparison_{home_team_clean}_vs_{away_team_clean}.png"
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
        return str(save_path)
    
    def plot_player_comparison(self, comparison_data: Dict, save_path: str = None) -> str:
        """Create player comparison visualization"""
        if "error" in comparison_data:
            logger.error(f"Cannot create player comparison: {comparison_data['error']}")
            return None
        
        df = pd.DataFrame(comparison_data['comparison_data'])
        
        if df.empty:
            logger.warning("No comparison data available")
            return None
        
        # Create subplots for different comparisons
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Goals comparison
        ax1.bar(df['name'], df['goals'], color='green', alpha=0.7)
        ax1.set_title('Total Goals')
        ax1.set_ylabel('Goals')
        plt.setp(ax1.get_xticklabels(), rotation=45, ha='right')
        
        # Assists comparison
        ax2.bar(df['name'], df['assists'], color='blue', alpha=0.7)
        ax2.set_title('Total Assists')
        ax2.set_ylabel('Assists')
        plt.setp(ax2.get_xticklabels(), rotation=45, ha='right')
        
        # Pass accuracy
        ax3.bar(df['name'], df['pass_accuracy'], color='orange', alpha=0.7)
        ax3.set_title('Pass Accuracy %')
        ax3.set_ylabel('Pass Accuracy %')
        ax3.set_ylim(0, 100)
        plt.setp(ax3.get_xticklabels(), rotation=45, ha='right')
        
        # Form score
        ax4.bar(df['name'], df['form_score'], color='purple', alpha=0.7)
        ax4.set_title('Current Form Score')
        ax4.set_ylabel('Form Score')
        plt.setp(ax4.get_xticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            save_path = self.output_dir / "player_comparison.png"
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
        return str(save_path)
    
    def create_season_summary_dashboard(self, league_data: Dict, save_path: str = None) -> str:
        """Create comprehensive season summary dashboard"""
        if "error" in league_data:
            logger.error("Cannot create season summary dashboard")
            return None
        
        # Create plotly dashboard with subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('League Standings (Top 10)', 'Top Scorers', 'Goals Distribution', 'Season Stats'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "histogram"}, {"type": "pie"}]]
        )
        
        # League standings
        if league_data.get('league_table'):
            league_df = pd.DataFrame(league_data['league_table']).head(10)
            fig.add_trace(
                go.Bar(x=league_df['team_name'], y=league_df['points'], name='Points'),
                row=1, col=1
            )
        
        # Top scorers
        if league_data.get('top_scorers'):
            scorers_df = pd.DataFrame(league_data['top_scorers']).head(10)
            fig.add_trace(
                go.Bar(x=scorers_df['first_name'] + ' ' + scorers_df['last_name'], 
                      y=scorers_df['total_goals'], name='Goals'),
                row=1, col=2
            )
        
        # Goals distribution (if we have match data)
        league_stats = league_data.get('league_stats', {})
        if league_stats:
            # Create sample distribution for visualization
            goals_data = np.random.poisson(league_stats.get('avg_goals_per_match', 2.5), 100)
            fig.add_trace(
                go.Histogram(x=goals_data, name='Goals per Match Distribution'),
                row=2, col=1
            )
        
        # Season stats pie chart
        insights = league_data.get('insights', {})
        if insights:
            fig.add_trace(
                go.Pie(labels=['Total Goals', 'Total Matches'], 
                      values=[league_stats.get('total_goals', 0), league_stats.get('total_matches', 0)],
                      name='Season Overview'),
                row=2, col=2
            )
        
        fig.update_layout(
            title_text="Season Summary Dashboard",
            showlegend=False,
            height=800
        )
        
        if save_path:
            fig.write_html(save_path)
        else:
            save_path = self.output_dir / "season_dashboard.html"
            fig.write_html(save_path)
        
        return str(save_path)
    
    def plot_goals_timeline(self, events_data: List[Dict], save_path: str = None) -> str:
        """Plot goals scored throughout a match"""
        goals = [event for event in events_data if event.get('type') == 'goal']
        
        if not goals:
            logger.warning("No goals to plot")
            return None
        
        fig, ax = plt.subplots(figsize=self.figsize)
        
        # Create timeline
        times = [goal['minute'] for goal in goals]
        teams = [goal['team'] for goal in goals]
        players = [goal['player'] for goal in goals]
        
        # Use different colors for different teams
        unique_teams = list(set(teams))
        colors = plt.cm.Set1(np.linspace(0, 1, len(unique_teams)))
        team_colors = dict(zip(unique_teams, colors))
        
        for i, (time, team, player) in enumerate(zip(times, teams, players)):
            ax.scatter(time, 0, c=[team_colors[team]], s=200, alpha=0.8)
            ax.annotate(f"{player}\n{team}", (time, 0), 
                       xytext=(0, 20 if i % 2 == 0 else -30), 
                       textcoords='offset points',
                       ha='center', fontsize=8,
                       bbox=dict(boxstyle='round,pad=0.3', fc=team_colors[team], alpha=0.3))
        
        ax.set_xlabel('Match Time (minutes)')
        ax.set_title('Goals Timeline')
        ax.set_xlim(0, 95)
        ax.set_ylim(-1, 1)
        ax.set_yticks([])
        ax.grid(True, axis='x', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            save_path = self.output_dir / "goals_timeline.png"
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
        return str(save_path)
    
    def save_all_visualizations(self, analysis_results: Dict) -> List[str]:
        """Save all visualizations and return list of file paths"""
        saved_files = []
        
        try:
            # Player analysis visualizations
            if 'player_analysis' in analysis_results:
                path = self.plot_player_performance_radar(analysis_results['player_analysis'])
                if path:
                    saved_files.append(path)
            
            # Team analysis visualizations  
            if 'team_analysis' in analysis_results:
                path = self.plot_team_form_chart(analysis_results['team_analysis'])
                if path:
                    saved_files.append(path)
            
            # Match analysis visualizations
            if 'match_analysis' in analysis_results:
                match_data = analysis_results['match_analysis']
                
                path = self.plot_match_timeline(match_data)
                if path:
                    saved_files.append(path)
                    
                path = self.plot_team_comparison_stats(match_data)
                if path:
                    saved_files.append(path)
            
            # League analysis visualizations
            if 'league_analysis' in analysis_results:
                league_data = analysis_results['league_analysis']
                
                path = self.plot_league_table(league_data)
                if path:
                    saved_files.append(path)
                    
                path = self.plot_top_scorers(league_data)
                if path:
                    saved_files.append(path)
                    
                path = self.create_season_summary_dashboard(league_data)
                if path:
                    saved_files.append(path)
            
            # Player comparison visualizations
            if 'player_comparison' in analysis_results:
                path = self.plot_player_comparison(analysis_results['player_comparison'])
                if path:
                    saved_files.append(path)
            
        except Exception as e:
            logger.error(f"Error creating visualizations: {e}")
        
        return saved_files
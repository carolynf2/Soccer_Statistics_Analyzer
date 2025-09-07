#!/usr/bin/env python3
"""
Soccer Statistics Analyzer
A comprehensive tool for analyzing soccer/football statistics using Python, SQL, and synthetic data.
"""

import click
import sys
import os
from pathlib import Path
from tabulate import tabulate
from colorama import Fore, Style, init
import logging

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database_manager import DatabaseManager
from statistics_analyzer import StatisticsAnalyzer
from visualizer import SoccerVisualizer

# Initialize colorama for cross-platform colored output
init(autoreset=True)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SoccerStatsAnalyzer:
    """Main application class for soccer statistics analysis"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.analyzer = StatisticsAnalyzer(self.db)
        self.visualizer = SoccerVisualizer()
    
    def check_database(self) -> bool:
        """Check if database exists and has data"""
        stats = self.db.get_database_stats()
        if not stats or stats.get('teams', 0) == 0:
            return False
        return True
    
    def display_database_stats(self):
        """Display database statistics"""
        stats = self.db.get_database_stats()
        
        print(f"\n{Fore.GREEN}=== Database Statistics ==={Style.RESET_ALL}")
        table_data = [[k.replace('_', ' ').title(), v] for k, v in stats.items()]
        print(tabulate(table_data, headers=['Table', 'Records'], tablefmt='grid'))
    
    def list_teams(self, league: str = None):
        """List all teams"""
        teams = self.db.get_teams(league=league)
        
        if teams.empty:
            print(f"{Fore.YELLOW}No teams found{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.GREEN}=== Teams ==={Style.RESET_ALL}")
        table_data = teams[['team_id', 'team_name', 'league', 'city', 'founded_year']].values.tolist()
        headers = ['ID', 'Team Name', 'League', 'City', 'Founded']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
    
    def list_players(self, team_id: int = None, position: str = None):
        """List players"""
        players = self.db.get_players(team_id=team_id, position=position)
        
        if players.empty:
            print(f"{Fore.YELLOW}No players found{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.GREEN}=== Players ==={Style.RESET_ALL}")
        table_data = players[['player_id', 'first_name', 'last_name', 'position', 'team_name', 'jersey_number']].values.tolist()
        headers = ['ID', 'First Name', 'Last Name', 'Position', 'Team', 'Jersey']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
    
    def analyze_player(self, player_id: int, season_id: int = None, save_viz: bool = False):
        """Analyze a specific player"""
        analysis = self.analyzer.analyze_player_performance(player_id, season_id)
        
        if "error" in analysis:
            print(f"{Fore.RED}Error: {analysis['error']}{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.GREEN}=== Player Analysis: {analysis['player_info']['name']} ==={Style.RESET_ALL}")
        
        # Basic stats
        basic = analysis['basic_stats']
        print(f"\n{Fore.CYAN}Basic Statistics:{Style.RESET_ALL}")
        print(f"Matches Played: {basic['matches_played']}")
        print(f"Goals: {basic['goals']} (Avg: {basic['goals_per_match']}/match)")
        print(f"Assists: {basic['assists']} (Avg: {basic['assists_per_match']}/match)")
        print(f"Total Minutes: {basic['total_minutes']}")
        if basic['minutes_per_goal'] > 0:
            print(f"Minutes per Goal: {basic['minutes_per_goal']}")
        
        # Shooting stats
        shooting = analysis['shooting']
        print(f"\n{Fore.CYAN}Shooting:{Style.RESET_ALL}")
        print(f"Shots: {shooting['total_shots']} (On Target: {shooting['shots_on_target']})")
        print(f"Shooting Accuracy: {shooting['shooting_accuracy']}%")
        print(f"Conversion Rate: {shooting['conversion_rate']}%")
        
        # Passing stats
        passing = analysis['passing']
        print(f"\n{Fore.CYAN}Passing:{Style.RESET_ALL}")
        print(f"Passes: {passing['total_passes']} (Completed: {passing['completed_passes']})")
        print(f"Pass Accuracy: {passing['pass_accuracy']}%")
        
        # Recent form
        form = analysis['recent_form']
        print(f"\n{Fore.CYAN}Recent Form (Last 5 matches):{Style.RESET_ALL}")
        print(f"Goals: {form['last_5_goals']}")
        print(f"Assists: {form['last_5_assists']}")
        print(f"Form Score: {form['form_score']}")
        
        # Create visualization if requested
        if save_viz:
            try:
                viz_path = self.visualizer.plot_player_performance_radar(analysis)
                print(f"\n{Fore.GREEN}Visualization saved: {viz_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Could not create visualization: {e}{Style.RESET_ALL}")
    
    def analyze_team(self, team_id: int, season_id: int = None, save_viz: bool = False):
        """Analyze a specific team"""
        analysis = self.analyzer.analyze_team_performance(team_id, season_id)
        
        if "error" in analysis:
            print(f"{Fore.RED}Error: {analysis['error']}{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.GREEN}=== Team Analysis: {analysis['team_info']['name']} ==={Style.RESET_ALL}")
        
        # League position
        position = analysis['league_position']
        print(f"\n{Fore.CYAN}League Performance:{Style.RESET_ALL}")
        print(f"Matches: {position['matches_played']} | W: {position['wins']} | D: {position['draws']} | L: {position['losses']}")
        print(f"Goals: {position['goals_for']} for, {position['goals_against']} against (Diff: {position['goal_difference']})")
        print(f"Points: {position['points']} (Avg: {position['points_per_match']}/match)")
        print(f"Win Percentage: {position['win_percentage']}%")
        
        # Home vs Away
        home_away = analysis['home_away']
        print(f"\n{Fore.CYAN}Home vs Away:{Style.RESET_ALL}")
        home = home_away['home']
        away = home_away['away']
        print(f"Home: {home['matches']} matches, {home['wins']}W-{home['draws']}D-{home['losses']}L, {home['points']} points")
        print(f"Away: {away['matches']} matches, {away['wins']}W-{away['draws']}D-{away['losses']}L, {away['points']} points")
        
        # Recent form
        form = analysis['recent_form']
        print(f"\n{Fore.CYAN}Recent Form:{Style.RESET_ALL}")
        print(f"Last {form['matches']} matches: {form['form_string']} ({form['points']} points)")
        
        # Create visualization if requested
        if save_viz:
            try:
                viz_path = self.visualizer.plot_team_form_chart(analysis)
                print(f"\n{Fore.GREEN}Visualization saved: {viz_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Could not create visualization: {e}{Style.RESET_ALL}")
    
    def show_league_table(self, season_id: int, save_viz: bool = False):
        """Show league table for a season"""
        league_table = self.db.get_league_table(season_id)
        
        if league_table.empty:
            print(f"{Fore.YELLOW}No league table data found for season{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.GREEN}=== League Table ==={Style.RESET_ALL}")
        
        table_data = league_table.values.tolist()
        headers = ['Pos', 'Team', 'MP', 'W', 'D', 'L', 'GF', 'GA', 'GD', 'Pts']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        
        # Create visualization if requested
        if save_viz:
            try:
                league_data = {'league_table': league_table.to_dict('records')}
                viz_path = self.visualizer.plot_league_table(league_data)
                print(f"\n{Fore.GREEN}Visualization saved: {viz_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Could not create visualization: {e}{Style.RESET_ALL}")
    
    def show_top_scorers(self, season_id: int = None, limit: int = 10):
        """Show top scorers"""
        top_scorers = self.db.get_top_scorers(season_id=season_id, limit=limit)
        
        if top_scorers.empty:
            print(f"{Fore.YELLOW}No top scorers data found{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.GREEN}=== Top Scorers ==={Style.RESET_ALL}")
        
        table_data = []
        for _, scorer in top_scorers.iterrows():
            table_data.append([
                f"{scorer['first_name']} {scorer['last_name']}",
                scorer['team_name'],
                scorer['position'],
                scorer['total_goals'],
                scorer['matches_played'],
                scorer['goals_per_match']
            ])
        
        headers = ['Player', 'Team', 'Position', 'Goals', 'Matches', 'Goals/Match']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
    
    def analyze_match(self, match_id: int, save_viz: bool = False):
        """Analyze a specific match"""
        analysis = self.analyzer.analyze_match(match_id)
        
        if "error" in analysis:
            print(f"{Fore.RED}Error: {analysis['error']}{Style.RESET_ALL}")
            return
        
        match_info = analysis['match_info']
        print(f"\n{Fore.GREEN}=== Match Analysis ==={Style.RESET_ALL}")
        print(f"{match_info['home_team']} {match_info['score']} {match_info['away_team']}")
        print(f"Date: {match_info['date']} | Stadium: {match_info['stadium']}")
        print(f"Attendance: {match_info['attendance']:,} | Referee: {match_info['referee']}")
        
        # Events summary
        events = analysis['events']['summary']
        print(f"\n{Fore.CYAN}Match Events:{Style.RESET_ALL}")
        print(f"Goals: {events['goals']} | Yellow Cards: {events['yellow_cards']} | Red Cards: {events['red_cards']}")
        
        # Team comparison if available
        if analysis.get('team_comparison'):
            comparison = analysis['team_comparison']
            print(f"\n{Fore.CYAN}Team Statistics:{Style.RESET_ALL}")
            print(f"Possession: {match_info['home_team']} {comparison['possession']['home']}% - {comparison['possession']['away']}% {match_info['away_team']}")
            print(f"Shots: {comparison['shots']['home']} - {comparison['shots']['away']}")
            print(f"Shots on Target: {comparison['shots_on_target']['home']} - {comparison['shots_on_target']['away']}")
        
        # Create visualization if requested
        if save_viz:
            try:
                viz_path = self.visualizer.plot_match_timeline(analysis)
                if viz_path:
                    print(f"\n{Fore.GREEN}Match timeline saved: {viz_path}{Style.RESET_ALL}")
                
                comp_path = self.visualizer.plot_team_comparison_stats(analysis)
                if comp_path:
                    print(f"{Fore.GREEN}Team comparison saved: {comp_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Could not create visualization: {e}{Style.RESET_ALL}")
    
    def compare_players(self, player_ids: list, season_id: int = None, save_viz: bool = False):
        """Compare multiple players"""
        comparison = self.analyzer.compare_players(player_ids, season_id)
        
        if "error" in comparison:
            print(f"{Fore.RED}Error: {comparison['error']}{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.GREEN}=== Player Comparison ==={Style.RESET_ALL}")
        
        # Display comparison table
        data = comparison['comparison_data']
        table_data = []
        for player in data:
            table_data.append([
                player['name'],
                player['position'],
                player['team'],
                player['matches'],
                player['goals'],
                player['assists'],
                player['goals_per_match'],
                player['pass_accuracy']
            ])
        
        headers = ['Player', 'Position', 'Team', 'Matches', 'Goals', 'Assists', 'G/M', 'Pass%']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        
        # Show summary
        summary = comparison['summary']
        print(f"\n{Fore.CYAN}Summary:{Style.RESET_ALL}")
        print(f"Best Goalscorer: {summary['best_goalscorer']}")
        print(f"Best Assist Provider: {summary['best_assist_provider']}")
        print(f"Best Current Form: {summary['best_current_form']}")
        print(f"Most Accurate Passer: {summary['most_accurate_passer']}")
        
        # Create visualization if requested
        if save_viz:
            try:
                viz_path = self.visualizer.plot_player_comparison(comparison)
                print(f"\n{Fore.GREEN}Comparison visualization saved: {viz_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Could not create visualization: {e}{Style.RESET_ALL}")

# CLI Interface
@click.group()
@click.version_option(version='1.0.0')
def cli():
    """Soccer Statistics Analyzer - Comprehensive soccer data analysis tool"""
    pass

@cli.command()
def setup():
    """Generate synthetic soccer data"""
    print(f"{Fore.YELLOW}Generating synthetic soccer data...{Style.RESET_ALL}")
    
    # Import and run data generator
    from data.data_generator import SoccerDataGenerator
    
    try:
        generator = SoccerDataGenerator()
        generator.generate_all_data()
        print(f"{Fore.GREEN}✓ Database setup complete!{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Error setting up database: {e}{Style.RESET_ALL}")
        sys.exit(1)

@cli.command()
def status():
    """Show database status and statistics"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found or empty. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.display_database_stats()

@cli.command()
@click.option('--league', help='Filter by league')
def teams(league):
    """List all teams"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.list_teams(league=league)

@cli.command()
@click.option('--team-id', type=int, help='Filter by team ID')
@click.option('--position', help='Filter by position')
def players(team_id, position):
    """List players"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.list_players(team_id=team_id, position=position)

@cli.command()
@click.argument('player_id', type=int)
@click.option('--season-id', type=int, help='Filter by season')
@click.option('--save-viz', is_flag=True, help='Save visualizations')
def player(player_id, season_id, save_viz):
    """Analyze a specific player"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.analyze_player(player_id, season_id=season_id, save_viz=save_viz)

@cli.command()
@click.argument('team_id', type=int)
@click.option('--season-id', type=int, help='Filter by season')
@click.option('--save-viz', is_flag=True, help='Save visualizations')
def team(team_id, season_id, save_viz):
    """Analyze a specific team"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.analyze_team(team_id, season_id=season_id, save_viz=save_viz)

@cli.command()
@click.argument('season_id', type=int)
@click.option('--save-viz', is_flag=True, help='Save visualizations')
def league(season_id, save_viz):
    """Show league table for a season"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.show_league_table(season_id, save_viz=save_viz)

@cli.command()
@click.option('--season-id', type=int, help='Filter by season')
@click.option('--limit', default=10, help='Number of top scorers to show')
def scorers(season_id, limit):
    """Show top scorers"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.show_top_scorers(season_id=season_id, limit=limit)

@cli.command()
@click.argument('match_id', type=int)
@click.option('--save-viz', is_flag=True, help='Save visualizations')
def match(match_id, save_viz):
    """Analyze a specific match"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.analyze_match(match_id, save_viz=save_viz)

@cli.command()
@click.argument('player_ids', nargs=-1, type=int, required=True)
@click.option('--season-id', type=int, help='Filter by season')
@click.option('--save-viz', is_flag=True, help='Save visualizations')
def compare(player_ids, season_id, save_viz):
    """Compare multiple players"""
    if len(player_ids) < 2:
        print(f"{Fore.RED}Error: Need at least 2 player IDs for comparison{Style.RESET_ALL}")
        return
    
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Database not found. Run 'python main.py setup' first.{Style.RESET_ALL}")
        return
    
    app.compare_players(list(player_ids), season_id=season_id, save_viz=save_viz)

@cli.command()
def demo():
    """Run a demo analysis with sample data"""
    app = SoccerStatsAnalyzer()
    
    if not app.check_database():
        print(f"{Fore.YELLOW}Setting up demo database...{Style.RESET_ALL}")
        # Run setup first
        from data.data_generator import SoccerDataGenerator
        generator = SoccerDataGenerator()
        generator.generate_all_data()
    
    print(f"\n{Fore.GREEN}=== Soccer Stats Analyzer Demo ==={Style.RESET_ALL}")
    
    # Show database stats
    app.display_database_stats()
    
    # Show some teams
    print(f"\n{Fore.CYAN}Sample Teams:{Style.RESET_ALL}")
    teams = app.db.get_teams().head(5)
    print(tabulate(teams[['team_id', 'team_name', 'league']].values.tolist(), 
                  headers=['ID', 'Team', 'League'], tablefmt='grid'))
    
    # Show league table
    seasons = app.db.get_seasons()
    if not seasons.empty:
        season_id = seasons.iloc[0]['season_id']
        print(f"\n{Fore.CYAN}League Table (Season {season_id}):{Style.RESET_ALL}")
        app.show_league_table(season_id)
        
        # Show top scorers
        print(f"\n{Fore.CYAN}Top Scorers:{Style.RESET_ALL}")
        app.show_top_scorers(season_id=season_id, limit=5)
    
    print(f"\n{Fore.GREEN}Demo complete! Use other commands to explore the data further.{Style.RESET_ALL}")

if __name__ == '__main__':
    cli()
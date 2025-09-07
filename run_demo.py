#!/usr/bin/env python3
"""
Quick demo script for Soccer Statistics Analyzer
Generates data and shows key features
"""

import sys
from pathlib import Path
import time
from colorama import Fore, Style, init

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Initialize colorama
init(autoreset=True)

def print_header(text):
    """Print formatted header"""
    print(f"\n{Fore.GREEN}{'=' * 60}")
    print(f"{Fore.GREEN}{text.center(60)}")
    print(f"{Fore.GREEN}{'=' * 60}{Style.RESET_ALL}\n")

def print_step(step, description):
    """Print step information"""
    print(f"{Fore.CYAN}Step {step}: {description}{Style.RESET_ALL}")

def wait_for_user():
    """Wait for user input to continue"""
    input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")

def main():
    """Run the demo"""
    print_header("SOCCER STATISTICS ANALYZER DEMO")
    
    print(f"{Fore.WHITE}Welcome to the Soccer Statistics Analyzer!")
    print(f"This demo will showcase the key features of the application.")
    print(f"The demo will:{Style.RESET_ALL}")
    print("  • Generate synthetic soccer data")
    print("  • Show database statistics") 
    print("  • Demonstrate player analysis")
    print("  • Show team analysis")
    print("  • Display league table")
    print("  • Create visualizations")
    
    wait_for_user()
    
    # Step 1: Generate data
    print_step(1, "Generating synthetic soccer data...")
    
    try:
        from data.data_generator import SoccerDataGenerator
        generator = SoccerDataGenerator()
        
        print("Creating database and generating data...")
        print("This may take a few moments...")
        
        start_time = time.time()
        generator.generate_all_data()
        end_time = time.time()
        
        print(f"{Fore.GREEN}✓ Data generation completed in {end_time - start_time:.2f} seconds{Style.RESET_ALL}")
        
    except Exception as e:
        print(f"{Fore.RED}Error generating data: {e}{Style.RESET_ALL}")
        return
    
    wait_for_user()
    
    # Step 2: Initialize components
    print_step(2, "Initializing analysis components...")
    
    from database_manager import DatabaseManager
    from statistics_analyzer import StatisticsAnalyzer
    from visualizer import SoccerVisualizer
    
    db = DatabaseManager()
    analyzer = StatisticsAnalyzer(db)
    visualizer = SoccerVisualizer()
    
    print(f"{Fore.GREEN}✓ Components initialized{Style.RESET_ALL}")
    
    wait_for_user()
    
    # Step 3: Show database stats
    print_step(3, "Database Statistics")
    
    stats = db.get_database_stats()
    print(f"\n{Fore.CYAN}Database Contents:{Style.RESET_ALL}")
    for table, count in stats.items():
        print(f"  {table.replace('_', ' ').title()}: {count:,}")
    
    wait_for_user()
    
    # Step 4: Show some teams
    print_step(4, "Sample Teams")
    
    teams = db.get_teams().head(5)
    print(f"\n{Fore.CYAN}First 5 Teams:{Style.RESET_ALL}")
    for _, team in teams.iterrows():
        print(f"  • {team['team_name']} ({team['league']}) - {team['city']}")
    
    wait_for_user()
    
    # Step 5: Player analysis
    print_step(5, "Player Analysis Example")
    
    players = db.get_players().head(3)
    if not players.empty:
        sample_player = players.iloc[0]
        player_id = sample_player['player_id']
        player_name = f"{sample_player['first_name']} {sample_player['last_name']}"
        
        print(f"Analyzing player: {Fore.YELLOW}{player_name}{Style.RESET_ALL}")
        
        analysis = analyzer.analyze_player_performance(player_id)
        
        if 'error' not in analysis:
            basic = analysis['basic_stats']
            print(f"\n{Fore.CYAN}Performance Summary:{Style.RESET_ALL}")
            print(f"  Position: {analysis['player_info']['position']}")
            print(f"  Team: {analysis['player_info']['team']}")
            print(f"  Matches: {basic['matches_played']}")
            print(f"  Goals: {basic['goals']} (avg: {basic['goals_per_match']}/match)")
            print(f"  Assists: {basic['assists']} (avg: {basic['assists_per_match']}/match)")
            
            shooting = analysis['shooting']
            print(f"  Shooting: {shooting['total_shots']} shots, {shooting['shooting_accuracy']}% accuracy")
            
            # Try to create visualization
            try:
                viz_path = visualizer.plot_player_performance_radar(analysis)
                print(f"\n{Fore.GREEN}✓ Player radar chart saved: {viz_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Note: Could not create visualization: {e}{Style.RESET_ALL}")
        
    wait_for_user()
    
    # Step 6: League table
    print_step(6, "League Table")
    
    seasons = db.get_seasons()
    if not seasons.empty:
        season_id = seasons.iloc[0]['season_id']
        season_name = seasons.iloc[0]['season_name']
        
        print(f"Season: {Fore.YELLOW}{season_name}{Style.RESET_ALL}")
        
        league_table = db.get_league_table(season_id)
        
        if not league_table.empty:
            print(f"\n{Fore.CYAN}Top 10 Teams:{Style.RESET_ALL}")
            print(f"{'Pos':<4} {'Team':<20} {'MP':<3} {'W':<3} {'D':<3} {'L':<3} {'Pts':<4}")
            print("-" * 50)
            
            for _, row in league_table.head(10).iterrows():
                print(f"{row['position']:<4} {row['team_name']:<20} {row['matches_played']:<3} "
                      f"{row['wins']:<3} {row['draws']:<3} {row['losses']:<3} {row['points']:<4}")
            
            # Try to create league table visualization
            try:
                league_data = {'league_table': league_table.to_dict('records')}
                viz_path = visualizer.plot_league_table(league_data)
                print(f"\n{Fore.GREEN}✓ League table saved: {viz_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Note: Could not create league table: {e}{Style.RESET_ALL}")
    
    wait_for_user()
    
    # Step 7: Top scorers
    print_step(7, "Top Scorers")
    
    if not seasons.empty:
        top_scorers = db.get_top_scorers(season_id=season_id, limit=5)
        
        if not top_scorers.empty:
            print(f"\n{Fore.CYAN}Top 5 Goal Scorers:{Style.RESET_ALL}")
            print(f"{'Player':<25} {'Team':<20} {'Goals':<6} {'Matches':<8}")
            print("-" * 60)
            
            for _, scorer in top_scorers.iterrows():
                name = f"{scorer['first_name']} {scorer['last_name']}"
                print(f"{name:<25} {scorer['team_name']:<20} {scorer['total_goals']:<6} {scorer['matches_played']:<8}")
    
    wait_for_user()
    
    # Step 8: Match analysis
    print_step(8, "Match Analysis Example")
    
    matches = db.get_matches().head(1)
    if not matches.empty:
        match = matches.iloc[0]
        match_id = match['match_id']
        
        print(f"Analyzing: {Fore.YELLOW}{match['home_team_name']} vs {match['away_team_name']}{Style.RESET_ALL}")
        print(f"Score: {match['home_score']}-{match['away_score']}")
        print(f"Date: {match['match_date']}")
        
        analysis = analyzer.analyze_match(match_id)
        
        if 'error' not in analysis:
            events = analysis['events']['summary']
            print(f"\n{Fore.CYAN}Match Summary:{Style.RESET_ALL}")
            print(f"  Goals: {events['goals']}")
            print(f"  Yellow Cards: {events['yellow_cards']}")
            print(f"  Red Cards: {events['red_cards']}")
            
            if analysis.get('team_comparison'):
                comparison = analysis['team_comparison']
                print(f"\n{Fore.CYAN}Team Stats:{Style.RESET_ALL}")
                print(f"  Possession: {comparison['possession']['home']}% - {comparison['possession']['away']}%")
                print(f"  Shots: {comparison['shots']['home']} - {comparison['shots']['away']}")
                print(f"  Pass Accuracy: {comparison['pass_accuracy']['home']}% - {comparison['pass_accuracy']['away']}%")
            
            # Try to create match visualization
            try:
                viz_path = visualizer.plot_match_timeline(analysis)
                if viz_path:
                    print(f"\n{Fore.GREEN}✓ Match timeline saved: {viz_path}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}Note: Could not create match timeline: {e}{Style.RESET_ALL}")
    
    wait_for_user()
    
    # Final step: Summary
    print_header("DEMO COMPLETE")
    
    print(f"{Fore.GREEN}✓ Demo completed successfully!{Style.RESET_ALL}")
    print(f"\n{Fore.CYAN}What you can do next:{Style.RESET_ALL}")
    print("  • Explore the CLI: python main.py --help")
    print("  • Analyze specific players: python main.py player <id>")
    print("  • View team statistics: python main.py team <id>")
    print("  • Compare players: python main.py compare <id1> <id2> <id3>")
    print("  • Check outputs/visualizations/ for generated charts")
    print("  • Run tests: python -m pytest tests/")
    
    print(f"\n{Fore.YELLOW}Example commands:{Style.RESET_ALL}")
    print("  python main.py demo          # Run full demo")
    print("  python main.py teams         # List all teams")
    print("  python main.py players       # List all players") 
    print("  python main.py league 1      # Show league table")
    print("  python main.py scorers       # Top scorers")
    
    print(f"\n{Fore.WHITE}Thank you for trying Soccer Statistics Analyzer!{Style.RESET_ALL}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Demo interrupted by user{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}Demo error: {e}{Style.RESET_ALL}")
        sys.exit(1)
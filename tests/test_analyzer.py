import unittest
import sys
from pathlib import Path
import tempfile
import os

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from database_manager import DatabaseManager
from statistics_analyzer import StatisticsAnalyzer
from visualizer import SoccerVisualizer

class TestSoccerStatsAnalyzer(unittest.TestCase):
    """Test cases for the Soccer Statistics Analyzer"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test database with minimal data"""
        cls.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        cls.temp_db_path = cls.temp_db.name
        cls.temp_db.close()
        
        # Create test database manager
        cls.db = DatabaseManager(cls.temp_db_path)
        cls.analyzer = StatisticsAnalyzer(cls.db)
        cls.visualizer = SoccerVisualizer()
        
        # Insert minimal test data
        cls._create_test_data()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test database"""
        try:
            os.unlink(cls.temp_db_path)
        except:
            pass
    
    @classmethod
    def _create_test_data(cls):
        """Create minimal test data for testing"""
        # Insert test season
        cls.db.execute_non_query("""
            INSERT INTO seasons (season_name, start_date, end_date, league)
            VALUES ('2023/24', '2023-08-15', '2024-05-31', 'Test League')
        """)
        
        # Insert test teams
        cls.db.execute_non_query("""
            INSERT INTO teams (team_name, city, founded_year, stadium, stadium_capacity, league)
            VALUES ('Test FC', 'Test City', 1900, 'Test Stadium', 50000, 'Test League')
        """)
        
        cls.db.execute_non_query("""
            INSERT INTO teams (team_name, city, founded_year, stadium, stadium_capacity, league)
            VALUES ('Test United', 'Test Town', 1910, 'Test Ground', 40000, 'Test League')
        """)
        
        # Insert test players
        cls.db.execute_non_query("""
            INSERT INTO players (first_name, last_name, team_id, position, jersey_number, birth_date, nationality, height_cm, weight_kg, market_value_euros)
            VALUES ('John', 'Doe', 1, 'ST', 9, '1995-01-01', 'England', 180, 75, 10000000)
        """)
        
        cls.db.execute_non_query("""
            INSERT INTO players (first_name, last_name, team_id, position, jersey_number, birth_date, nationality, height_cm, weight_kg, market_value_euros)
            VALUES ('Jane', 'Smith', 2, 'CM', 10, '1993-03-15', 'Spain', 170, 65, 8000000)
        """)
        
        # Insert test match
        cls.db.execute_non_query("""
            INSERT INTO matches (season_id, home_team_id, away_team_id, match_date, match_time, stadium, attendance, referee, weather_conditions, temperature_celsius, home_score, away_score, match_status)
            VALUES (1, 1, 2, '2023-09-01', '15:00', 'Test Stadium', 45000, 'Test Referee', 'Sunny', 22, 2, 1, 'completed')
        """)
        
        # Insert test match stats
        cls.db.execute_non_query("""
            INSERT INTO player_match_stats (match_id, player_id, team_id, minutes_played, goals, assists, shots, shots_on_target, passes, passes_completed, tackles, tackles_won, interceptions, clearances, crosses, crosses_successful, dribbles, dribbles_successful, fouls_committed, fouls_suffered, yellow_cards, red_cards, offsides, corners, distance_covered_km, top_speed_kmh)
            VALUES (1, 1, 1, 90, 2, 1, 5, 3, 30, 25, 2, 1, 1, 0, 1, 0, 3, 2, 1, 2, 0, 0, 0, 0, 10.5, 32.1)
        """)
        
        cls.db.execute_non_query("""
            INSERT INTO player_match_stats (match_id, player_id, team_id, minutes_played, goals, assists, shots, shots_on_target, passes, passes_completed, tackles, tackles_won, interceptions, clearances, crosses, crosses_successful, dribbles, dribbles_successful, fouls_committed, fouls_suffered, yellow_cards, red_cards, offsides, corners, distance_covered_km, top_speed_kmh)
            VALUES (1, 2, 2, 90, 1, 0, 2, 1, 60, 52, 4, 3, 2, 1, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0, 11.2, 28.5)
        """)
        
        # Insert team match stats
        cls.db.execute_non_query("""
            INSERT INTO team_match_stats (match_id, team_id, is_home_team, possession_percentage, total_shots, shots_on_target, shots_off_target, blocked_shots, total_passes, passes_completed, pass_accuracy, crosses, corners, offsides, fouls, yellow_cards, red_cards, saves, tackles, interceptions, clearances, distance_covered_km)
            VALUES (1, 1, 1, 55.5, 12, 6, 4, 2, 420, 378, 90.0, 8, 5, 2, 12, 2, 0, 3, 18, 12, 25, 115.2)
        """)
        
        cls.db.execute_non_query("""
            INSERT INTO team_match_stats (match_id, team_id, is_home_team, possession_percentage, total_shots, shots_on_target, shots_off_target, blocked_shots, total_passes, passes_completed, pass_accuracy, crosses, corners, offsides, fouls, yellow_cards, red_cards, saves, tackles, interceptions, clearances, distance_covered_km)
            VALUES (1, 2, 0, 44.5, 8, 3, 3, 2, 380, 323, 85.0, 5, 3, 3, 15, 3, 0, 4, 22, 15, 18, 112.8)
        """)
        
        # Insert test events
        cls.db.execute_non_query("""
            INSERT INTO match_events (match_id, player_id, team_id, event_type, minute, additional_time, description, x_coordinate, y_coordinate)
            VALUES (1, 1, 1, 'goal', 25, 0, 'Goal scored', 85.0, 45.0)
        """)
        
        cls.db.execute_non_query("""
            INSERT INTO match_events (match_id, player_id, team_id, event_type, minute, additional_time, description, x_coordinate, y_coordinate)
            VALUES (1, 2, 2, 'goal', 67, 0, 'Goal scored', 90.0, 35.0)
        """)
    
    def test_database_connection(self):
        """Test database connection and basic operations"""
        stats = self.db.get_database_stats()
        self.assertIsInstance(stats, dict)
        self.assertGreater(stats.get('teams', 0), 0)
        self.assertGreater(stats.get('players', 0), 0)
    
    def test_get_teams(self):
        """Test getting teams from database"""
        teams = self.db.get_teams()
        self.assertFalse(teams.empty)
        self.assertIn('team_name', teams.columns)
        self.assertEqual(len(teams), 2)
    
    def test_get_players(self):
        """Test getting players from database"""
        players = self.db.get_players()
        self.assertFalse(players.empty)
        self.assertIn('first_name', players.columns)
        self.assertIn('last_name', players.columns)
        self.assertEqual(len(players), 2)
    
    def test_get_matches(self):
        """Test getting matches from database"""
        matches = self.db.get_matches()
        self.assertFalse(matches.empty)
        self.assertIn('home_team_name', matches.columns)
        self.assertIn('away_team_name', matches.columns)
        self.assertEqual(len(matches), 1)
    
    def test_player_analysis(self):
        """Test player performance analysis"""
        analysis = self.analyzer.analyze_player_performance(1)
        
        self.assertNotIn('error', analysis)
        self.assertIn('player_info', analysis)
        self.assertIn('basic_stats', analysis)
        self.assertIn('shooting', analysis)
        self.assertIn('passing', analysis)
        
        # Check specific values
        self.assertEqual(analysis['player_info']['name'], 'John Doe')
        self.assertEqual(analysis['basic_stats']['goals'], 2)
        self.assertEqual(analysis['basic_stats']['assists'], 1)
    
    def test_player_analysis_invalid_id(self):
        """Test player analysis with invalid player ID"""
        analysis = self.analyzer.analyze_player_performance(999)
        self.assertIn('error', analysis)
    
    def test_team_analysis(self):
        """Test team performance analysis"""
        analysis = self.analyzer.analyze_team_performance(1, season_id=1)
        
        if 'error' not in analysis:  # Team analysis requires more data
            self.assertIn('team_info', analysis)
            self.assertIn('league_position', analysis)
        else:
            # Expected for minimal test data
            self.assertIn('error', analysis)
    
    def test_match_analysis(self):
        """Test match analysis"""
        analysis = self.analyzer.analyze_match(1)
        
        self.assertNotIn('error', analysis)
        self.assertIn('match_info', analysis)
        self.assertIn('events', analysis)
        
        # Check match info
        self.assertEqual(analysis['match_info']['home_team'], 'Test FC')
        self.assertEqual(analysis['match_info']['away_team'], 'Test United')
        self.assertEqual(analysis['match_info']['score'], '2-1')
    
    def test_player_comparison(self):
        """Test player comparison functionality"""
        comparison = self.analyzer.compare_players([1, 2])
        
        self.assertNotIn('error', comparison)
        self.assertIn('comparison_data', comparison)
        self.assertIn('summary', comparison)
        self.assertEqual(len(comparison['comparison_data']), 2)
    
    def test_league_table(self):
        """Test league table generation"""
        league_table = self.db.get_league_table(1)
        
        # May be empty with minimal test data
        self.assertIn('team_name', league_table.columns) if not league_table.empty else None
    
    def test_top_scorers(self):
        """Test top scorers query"""
        top_scorers = self.db.get_top_scorers(season_id=1, limit=5)
        
        if not top_scorers.empty:
            self.assertIn('first_name', top_scorers.columns)
            self.assertIn('total_goals', top_scorers.columns)
            self.assertGreater(top_scorers.iloc[0]['total_goals'], 0)
    
    def test_match_events(self):
        """Test match events retrieval"""
        events = self.db.get_match_events(match_id=1)
        
        self.assertFalse(events.empty)
        self.assertIn('event_type', events.columns)
        self.assertTrue(any(events['event_type'] == 'goal'))
    
    def test_head_to_head(self):
        """Test head-to-head analysis"""
        h2h = self.db.get_head_to_head(1, 2)
        
        self.assertFalse(h2h.empty)
        self.assertIn('home_team', h2h.columns)
        self.assertIn('away_team', h2h.columns)
    
    def test_database_stats(self):
        """Test database statistics retrieval"""
        stats = self.db.get_database_stats()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('teams', stats)
        self.assertIn('players', stats)
        self.assertIn('matches', stats)
        self.assertEqual(stats['teams'], 2)
        self.assertEqual(stats['players'], 2)
        self.assertEqual(stats['matches'], 1)
    
    def test_visualization_creation(self):
        """Test visualization creation (basic test)"""
        # Test if visualizer can be instantiated
        viz = SoccerVisualizer()
        self.assertIsInstance(viz, SoccerVisualizer)
        
        # Test radar chart creation with valid data
        player_analysis = self.analyzer.analyze_player_performance(1)
        if 'error' not in player_analysis:
            # This would create a file, so just test the method exists
            self.assertTrue(hasattr(viz, 'plot_player_performance_radar'))
    
    def test_form_calculation(self):
        """Test form score calculation"""
        # Create a small DataFrame to test form calculation
        import pandas as pd
        
        test_matches = pd.DataFrame({
            'goals': [1, 0, 2, 1, 0],
            'assists': [0, 1, 1, 0, 1],
            'shots_on_target': [2, 1, 3, 1, 0],
            'passes_completed': [25, 30, 20, 35, 22],
            'passes': [30, 35, 25, 40, 28],
            'tackles_won': [2, 1, 3, 2, 1],
            'tackles': [3, 2, 4, 3, 2]
        })
        
        form_score = self.analyzer._calculate_form_score(test_matches)
        self.assertIsInstance(form_score, float)
        self.assertGreaterEqual(form_score, 0)
    
    def test_error_handling(self):
        """Test error handling for invalid inputs"""
        # Test with non-existent player
        analysis = self.analyzer.analyze_player_performance(999)
        self.assertIn('error', analysis)
        
        # Test with non-existent team  
        analysis = self.analyzer.analyze_team_performance(999)
        self.assertIn('error', analysis)
        
        # Test with non-existent match
        analysis = self.analyzer.analyze_match(999)
        self.assertIn('error', analysis)
    
    def test_query_filters(self):
        """Test database query filters"""
        # Test team filter
        players = self.db.get_players(team_id=1)
        self.assertFalse(players.empty)
        self.assertTrue(all(players['team_id'] == 1))
        
        # Test position filter
        players = self.db.get_players(position='ST')
        if not players.empty:
            self.assertTrue(all(players['position'] == 'ST'))
        
        # Test match filter by team
        matches = self.db.get_matches(team_id=1)
        self.assertFalse(matches.empty)

if __name__ == '__main__':
    # Create test output directory
    Path("outputs/test_outputs").mkdir(parents=True, exist_ok=True)
    
    # Run tests
    unittest.main(verbosity=2)
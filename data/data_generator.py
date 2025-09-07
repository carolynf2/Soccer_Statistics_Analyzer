import sqlite3
import random
import datetime
from faker import Faker
import numpy as np
from pathlib import Path

fake = Faker()

class SoccerDataGenerator:
    def __init__(self, db_path="database/soccer_stats.db"):
        self.db_path = db_path
        self.conn = None
        self.teams = []
        self.players = []
        self.seasons = []
        
        # Soccer-specific data
        self.positions = ['GK', 'CB', 'LB', 'RB', 'CDM', 'CM', 'CAM', 'LM', 'RM', 'LW', 'RW', 'CF', 'ST']
        self.leagues = ['Premier League', 'La Liga', 'Bundesliga', 'Serie A', 'Ligue 1']
        self.weather_conditions = ['Sunny', 'Cloudy', 'Rainy', 'Overcast', 'Clear', 'Light Rain', 'Heavy Rain']
        self.event_types = ['goal', 'assist', 'yellow_card', 'red_card', 'substitution', 'corner', 'offside', 'foul']
        
        # Team names by league
        self.team_names = {
            'Premier League': [
                'Manchester United', 'Manchester City', 'Liverpool', 'Chelsea', 'Arsenal',
                'Tottenham Hotspur', 'Newcastle United', 'Brighton', 'West Ham United',
                'Aston Villa', 'Crystal Palace', 'Fulham', 'Brentford', 'Wolves',
                'Everton', 'Nottingham Forest', 'Bournemouth', 'Sheffield United',
                'Burnley', 'Luton Town'
            ],
            'La Liga': [
                'Real Madrid', 'Barcelona', 'Atletico Madrid', 'Sevilla', 'Real Sociedad',
                'Villarreal', 'Real Betis', 'Valencia', 'Athletic Bilbao', 'Osasuna',
                'Getafe', 'Las Palmas', 'Girona', 'Rayo Vallecano', 'Mallorca',
                'Cadiz', 'Celta Vigo', 'Alaves', 'Granada', 'Almeria'
            ]
        }
        
        # Stadium names
        self.stadiums = [
            'Old Trafford', 'Etihad Stadium', 'Anfield', 'Stamford Bridge', 'Emirates Stadium',
            'Tottenham Hotspur Stadium', 'St. James Park', 'London Stadium', 'Villa Park',
            'Santiago Bernabeu', 'Camp Nou', 'Wanda Metropolitano', 'Estadio de la Ceramica',
            'Allianz Arena', 'Signal Iduna Park', 'Olympiastadion', 'San Siro'
        ]
    
    def connect_db(self):
        """Create database connection and initialize schema"""
        # Ensure database directory exists
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(exist_ok=True)
        
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        
        # Load and execute schema
        schema_path = Path("database/schema.sql")
        if schema_path.exists():
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
                self.conn.executescript(schema_sql)
        
        self.conn.commit()
    
    def generate_teams(self, num_teams_per_league=20):
        """Generate teams data"""
        teams_data = []
        
        for league in ['Premier League', 'La Liga']:
            team_names = self.team_names.get(league, [])[:num_teams_per_league]
            
            for i, team_name in enumerate(team_names):
                team_data = {
                    'team_name': team_name,
                    'city': fake.city(),
                    'founded_year': random.randint(1880, 1950),
                    'stadium': random.choice(self.stadiums),
                    'stadium_capacity': random.randint(25000, 85000),
                    'league': league
                }
                teams_data.append(team_data)
        
        # Insert teams into database
        cursor = self.conn.cursor()
        for team in teams_data:
            cursor.execute("""
                INSERT INTO teams (team_name, city, founded_year, stadium, stadium_capacity, league)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (team['team_name'], team['city'], team['founded_year'], 
                  team['stadium'], team['stadium_capacity'], team['league']))
        
        self.conn.commit()
        
        # Get team IDs for later use
        cursor.execute("SELECT team_id, team_name, league FROM teams")
        self.teams = cursor.fetchall()
        print(f"Generated {len(teams_data)} teams")
    
    def generate_players(self, players_per_team=25):
        """Generate players data"""
        players_data = []
        
        for team_id, team_name, league in self.teams:
            # Generate squad with realistic position distribution
            positions_distribution = {
                'GK': 3, 'CB': 4, 'LB': 2, 'RB': 2, 'CDM': 2, 'CM': 4, 
                'CAM': 2, 'LM': 1, 'RM': 1, 'LW': 2, 'RW': 2, 'CF': 1, 'ST': 3
            }
            
            jersey_numbers = list(range(1, 100))
            random.shuffle(jersey_numbers)
            jersey_idx = 0
            
            for position, count in positions_distribution.items():
                for _ in range(count):
                    birth_date = fake.date_between(start_date='-35y', end_date='-18y')
                    player_data = {
                        'first_name': fake.first_name_male(),
                        'last_name': fake.last_name(),
                        'team_id': team_id,
                        'position': position,
                        'jersey_number': jersey_numbers[jersey_idx],
                        'birth_date': birth_date,
                        'nationality': fake.country(),
                        'height_cm': random.randint(165, 205),
                        'weight_kg': random.randint(60, 95),
                        'market_value_euros': random.randint(100000, 100000000)
                    }
                    players_data.append(player_data)
                    jersey_idx += 1
        
        # Insert players into database
        cursor = self.conn.cursor()
        for player in players_data:
            cursor.execute("""
                INSERT INTO players (first_name, last_name, team_id, position, jersey_number,
                                   birth_date, nationality, height_cm, weight_kg, market_value_euros)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (player['first_name'], player['last_name'], player['team_id'],
                  player['position'], player['jersey_number'], player['birth_date'],
                  player['nationality'], player['height_cm'], player['weight_kg'],
                  player['market_value_euros']))
        
        self.conn.commit()
        
        # Get player IDs for later use
        cursor.execute("SELECT player_id, team_id, position FROM players")
        self.players = cursor.fetchall()
        print(f"Generated {len(players_data)} players")
    
    def generate_seasons(self, num_seasons=3):
        """Generate seasons data"""
        seasons_data = []
        current_year = datetime.datetime.now().year
        
        for i in range(num_seasons):
            start_year = current_year - num_seasons + i
            season_data = {
                'season_name': f"{start_year}/{start_year + 1}",
                'start_date': datetime.date(start_year, 8, 15),
                'end_date': datetime.date(start_year + 1, 5, 31),
                'league': 'Premier League'  # For simplicity, focusing on one league
            }
            seasons_data.append(season_data)
        
        # Insert seasons into database
        cursor = self.conn.cursor()
        for season in seasons_data:
            cursor.execute("""
                INSERT INTO seasons (season_name, start_date, end_date, league)
                VALUES (?, ?, ?, ?)
            """, (season['season_name'], season['start_date'], 
                  season['end_date'], season['league']))
        
        self.conn.commit()
        
        # Get season IDs for later use
        cursor.execute("SELECT season_id, season_name FROM seasons")
        self.seasons = cursor.fetchall()
        print(f"Generated {len(seasons_data)} seasons")
    
    def generate_matches(self, matches_per_season=380):
        """Generate matches data for each season"""
        premier_league_teams = [team for team in self.teams if team[2] == 'Premier League']
        
        for season_id, season_name in self.seasons:
            matches_data = []
            
            # Generate round-robin tournament (each team plays every other team twice)
            teams_in_league = premier_league_teams[:20]  # Take first 20 Premier League teams
            
            for i, home_team in enumerate(teams_in_league):
                for j, away_team in enumerate(teams_in_league):
                    if i != j:  # Teams can't play against themselves
                        # Home match
                        match_date = fake.date_between(
                            start_date=f'-{3 - (season_id - 1)}y',
                            end_date=f'-{2 - (season_id - 1)}y'
                        )
                        
                        home_score = np.random.poisson(1.5)  # Average goals per team
                        away_score = np.random.poisson(1.2)  # Slightly lower for away team
                        
                        match_data = {
                            'season_id': season_id,
                            'home_team_id': home_team[0],
                            'away_team_id': away_team[0],
                            'match_date': match_date,
                            'match_time': fake.time(),
                            'stadium': random.choice(self.stadiums),
                            'attendance': random.randint(20000, 80000),
                            'referee': fake.name(),
                            'weather_conditions': random.choice(self.weather_conditions),
                            'temperature_celsius': random.randint(-5, 35),
                            'home_score': home_score,
                            'away_score': away_score,
                            'match_status': 'completed'
                        }
                        matches_data.append(match_data)
            
            # Limit to specified number of matches and shuffle for realism
            matches_data = matches_data[:matches_per_season]
            random.shuffle(matches_data)
            
            # Insert matches into database
            cursor = self.conn.cursor()
            for match in matches_data:
                cursor.execute("""
                    INSERT INTO matches (season_id, home_team_id, away_team_id, match_date,
                                       match_time, stadium, attendance, referee, weather_conditions,
                                       temperature_celsius, home_score, away_score, match_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (match['season_id'], match['home_team_id'], match['away_team_id'],
                      match['match_date'], match['match_time'], match['stadium'],
                      match['attendance'], match['referee'], match['weather_conditions'],
                      match['temperature_celsius'], match['home_score'], match['away_score'],
                      match['match_status']))
            
            self.conn.commit()
            print(f"Generated {len(matches_data)} matches for season {season_name}")
    
    def generate_match_events(self):
        """Generate match events (goals, cards, etc.)"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT match_id, home_team_id, away_team_id, home_score, away_score FROM matches")
        matches = cursor.fetchall()
        
        for match_id, home_team_id, away_team_id, home_score, away_score in matches:
            events_data = []
            
            # Generate goal events
            total_goals = home_score + away_score
            home_goals_generated = 0
            away_goals_generated = 0
            
            for _ in range(total_goals):
                if home_goals_generated < home_score and away_goals_generated < away_score:
                    # Randomly assign goal to home or away team
                    if random.choice([True, False]):
                        team_id = home_team_id
                        home_goals_generated += 1
                    else:
                        team_id = away_team_id
                        away_goals_generated += 1
                elif home_goals_generated < home_score:
                    team_id = home_team_id
                    home_goals_generated += 1
                else:
                    team_id = away_team_id
                    away_goals_generated += 1
                
                # Get random player from scoring team
                cursor.execute("SELECT player_id FROM players WHERE team_id = ? AND position IN ('ST', 'CF', 'CAM', 'CM', 'LW', 'RW')", (team_id,))
                players = cursor.fetchall()
                if players:
                    player_id = random.choice(players)[0]
                    
                    event_data = {
                        'match_id': match_id,
                        'player_id': player_id,
                        'team_id': team_id,
                        'event_type': 'goal',
                        'minute': random.randint(1, 90),
                        'additional_time': random.randint(0, 5) if random.random() < 0.3 else 0,
                        'description': 'Goal scored',
                        'x_coordinate': random.uniform(70, 100),
                        'y_coordinate': random.uniform(20, 80)
                    }
                    events_data.append(event_data)
            
            # Generate yellow cards (2-6 per match)
            num_yellow_cards = random.randint(2, 6)
            for _ in range(num_yellow_cards):
                team_id = random.choice([home_team_id, away_team_id])
                cursor.execute("SELECT player_id FROM players WHERE team_id = ?", (team_id,))
                players = cursor.fetchall()
                if players:
                    player_id = random.choice(players)[0]
                    
                    event_data = {
                        'match_id': match_id,
                        'player_id': player_id,
                        'team_id': team_id,
                        'event_type': 'yellow_card',
                        'minute': random.randint(1, 90),
                        'additional_time': 0,
                        'description': 'Yellow card',
                        'x_coordinate': random.uniform(0, 100),
                        'y_coordinate': random.uniform(0, 100)
                    }
                    events_data.append(event_data)
            
            # Generate red cards (0-1 per match, rare)
            if random.random() < 0.1:  # 10% chance of red card
                team_id = random.choice([home_team_id, away_team_id])
                cursor.execute("SELECT player_id FROM players WHERE team_id = ?", (team_id,))
                players = cursor.fetchall()
                if players:
                    player_id = random.choice(players)[0]
                    
                    event_data = {
                        'match_id': match_id,
                        'player_id': player_id,
                        'team_id': team_id,
                        'event_type': 'red_card',
                        'minute': random.randint(20, 90),
                        'additional_time': 0,
                        'description': 'Red card',
                        'x_coordinate': random.uniform(0, 100),
                        'y_coordinate': random.uniform(0, 100)
                    }
                    events_data.append(event_data)
            
            # Insert events into database
            for event in events_data:
                cursor.execute("""
                    INSERT INTO match_events (match_id, player_id, team_id, event_type,
                                            minute, additional_time, description, x_coordinate, y_coordinate)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (event['match_id'], event['player_id'], event['team_id'],
                      event['event_type'], event['minute'], event['additional_time'],
                      event['description'], event['x_coordinate'], event['y_coordinate']))
        
        self.conn.commit()
        print("Generated match events")
    
    def generate_player_match_stats(self):
        """Generate detailed player statistics for each match"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT match_id, home_team_id, away_team_id FROM matches")
        matches = cursor.fetchall()
        
        for match_id, home_team_id, away_team_id in matches:
            for team_id in [home_team_id, away_team_id]:
                # Get players for this team
                cursor.execute("SELECT player_id, position FROM players WHERE team_id = ?", (team_id,))
                team_players = cursor.fetchall()
                
                # Select starting XI + substitutes
                starters = random.sample(team_players, min(11, len(team_players)))
                substitutes = [p for p in team_players if p not in starters]
                
                for player_id, position in starters:
                    # Generate realistic stats based on position
                    stats = self._generate_realistic_player_stats(position, is_starter=True)
                    stats['match_id'] = match_id
                    stats['player_id'] = player_id
                    stats['team_id'] = team_id
                    
                    cursor.execute("""
                        INSERT INTO player_match_stats (
                            match_id, player_id, team_id, minutes_played, goals, assists,
                            shots, shots_on_target, passes, passes_completed, tackles, tackles_won,
                            interceptions, clearances, crosses, crosses_successful, dribbles,
                            dribbles_successful, fouls_committed, fouls_suffered, yellow_cards,
                            red_cards, offsides, corners, distance_covered_km, top_speed_kmh
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (stats['match_id'], stats['player_id'], stats['team_id'],
                          stats['minutes_played'], stats['goals'], stats['assists'],
                          stats['shots'], stats['shots_on_target'], stats['passes'],
                          stats['passes_completed'], stats['tackles'], stats['tackles_won'],
                          stats['interceptions'], stats['clearances'], stats['crosses'],
                          stats['crosses_successful'], stats['dribbles'], stats['dribbles_successful'],
                          stats['fouls_committed'], stats['fouls_suffered'], stats['yellow_cards'],
                          stats['red_cards'], stats['offsides'], stats['corners'],
                          stats['distance_covered_km'], stats['top_speed_kmh']))
                
                # Add some substitute appearances
                num_subs = min(3, len(substitutes))
                if num_subs > 0:
                    subs_used = random.sample(substitutes, num_subs)
                    for player_id, position in subs_used:
                        stats = self._generate_realistic_player_stats(position, is_starter=False)
                        stats['match_id'] = match_id
                        stats['player_id'] = player_id
                        stats['team_id'] = team_id
                        
                        cursor.execute("""
                            INSERT INTO player_match_stats (
                                match_id, player_id, team_id, minutes_played, goals, assists,
                                shots, shots_on_target, passes, passes_completed, tackles, tackles_won,
                                interceptions, clearances, crosses, crosses_successful, dribbles,
                                dribbles_successful, fouls_committed, fouls_suffered, yellow_cards,
                                red_cards, offsides, corners, distance_covered_km, top_speed_kmh
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (stats['match_id'], stats['player_id'], stats['team_id'],
                              stats['minutes_played'], stats['goals'], stats['assists'],
                              stats['shots'], stats['shots_on_target'], stats['passes'],
                              stats['passes_completed'], stats['tackles'], stats['tackles_won'],
                              stats['interceptions'], stats['clearances'], stats['crosses'],
                              stats['crosses_successful'], stats['dribbles'], stats['dribbles_successful'],
                              stats['fouls_committed'], stats['fouls_suffered'], stats['yellow_cards'],
                              stats['red_cards'], stats['offsides'], stats['corners'],
                              stats['distance_covered_km'], stats['top_speed_kmh']))
        
        self.conn.commit()
        print("Generated player match statistics")
    
    def _generate_realistic_player_stats(self, position, is_starter=True):
        """Generate realistic player statistics based on position"""
        base_minutes = 90 if is_starter else random.randint(10, 45)
        
        # Position-specific stat generation
        if position == 'GK':
            return {
                'minutes_played': base_minutes,
                'goals': 0,
                'assists': random.choices([0, 1], weights=[0.98, 0.02])[0],
                'shots': 0,
                'shots_on_target': 0,
                'passes': random.randint(25, 45),
                'passes_completed': random.randint(20, 42),
                'tackles': 0,
                'tackles_won': 0,
                'interceptions': random.randint(0, 3),
                'clearances': random.randint(2, 8),
                'crosses': 0,
                'crosses_successful': 0,
                'dribbles': 0,
                'dribbles_successful': 0,
                'fouls_committed': random.randint(0, 1),
                'fouls_suffered': random.randint(0, 1),
                'yellow_cards': random.choices([0, 1], weights=[0.9, 0.1])[0],
                'red_cards': random.choices([0, 1], weights=[0.99, 0.01])[0],
                'offsides': 0,
                'corners': 0,
                'distance_covered_km': round(random.uniform(4, 7), 2),
                'top_speed_kmh': round(random.uniform(20, 28), 1)
            }
        elif position in ['CB']:
            return {
                'minutes_played': base_minutes,
                'goals': random.choices([0, 1], weights=[0.95, 0.05])[0],
                'assists': random.choices([0, 1], weights=[0.9, 0.1])[0],
                'shots': random.randint(0, 2),
                'shots_on_target': random.randint(0, 1),
                'passes': random.randint(40, 80),
                'passes_completed': random.randint(35, 72),
                'tackles': random.randint(2, 8),
                'tackles_won': random.randint(1, 6),
                'interceptions': random.randint(1, 5),
                'clearances': random.randint(3, 12),
                'crosses': random.randint(0, 2),
                'crosses_successful': random.randint(0, 1),
                'dribbles': random.randint(0, 3),
                'dribbles_successful': random.randint(0, 2),
                'fouls_committed': random.randint(0, 3),
                'fouls_suffered': random.randint(0, 2),
                'yellow_cards': random.choices([0, 1], weights=[0.85, 0.15])[0],
                'red_cards': random.choices([0, 1], weights=[0.98, 0.02])[0],
                'offsides': 0,
                'corners': 0,
                'distance_covered_km': round(random.uniform(8, 11), 2),
                'top_speed_kmh': round(random.uniform(28, 34), 1)
            }
        elif position in ['LB', 'RB']:
            return {
                'minutes_played': base_minutes,
                'goals': random.choices([0, 1], weights=[0.9, 0.1])[0],
                'assists': random.choices([0, 1, 2], weights=[0.7, 0.25, 0.05])[0],
                'shots': random.randint(0, 3),
                'shots_on_target': random.randint(0, 2),
                'passes': random.randint(35, 65),
                'passes_completed': random.randint(28, 58),
                'tackles': random.randint(2, 6),
                'tackles_won': random.randint(1, 4),
                'interceptions': random.randint(1, 4),
                'clearances': random.randint(1, 6),
                'crosses': random.randint(2, 8),
                'crosses_successful': random.randint(1, 4),
                'dribbles': random.randint(1, 5),
                'dribbles_successful': random.randint(0, 3),
                'fouls_committed': random.randint(0, 3),
                'fouls_suffered': random.randint(0, 3),
                'yellow_cards': random.choices([0, 1], weights=[0.8, 0.2])[0],
                'red_cards': random.choices([0, 1], weights=[0.98, 0.02])[0],
                'offsides': random.randint(0, 1),
                'corners': 0,
                'distance_covered_km': round(random.uniform(10, 13), 2),
                'top_speed_kmh': round(random.uniform(32, 36), 1)
            }
        elif position in ['CDM', 'CM']:
            return {
                'minutes_played': base_minutes,
                'goals': random.choices([0, 1], weights=[0.85, 0.15])[0],
                'assists': random.choices([0, 1, 2], weights=[0.6, 0.3, 0.1])[0],
                'shots': random.randint(1, 4),
                'shots_on_target': random.randint(0, 2),
                'passes': random.randint(50, 100),
                'passes_completed': random.randint(42, 90),
                'tackles': random.randint(2, 7),
                'tackles_won': random.randint(1, 5),
                'interceptions': random.randint(1, 5),
                'clearances': random.randint(1, 4),
                'crosses': random.randint(0, 4),
                'crosses_successful': random.randint(0, 2),
                'dribbles': random.randint(1, 6),
                'dribbles_successful': random.randint(0, 4),
                'fouls_committed': random.randint(0, 3),
                'fouls_suffered': random.randint(1, 4),
                'yellow_cards': random.choices([0, 1], weights=[0.75, 0.25])[0],
                'red_cards': random.choices([0, 1], weights=[0.98, 0.02])[0],
                'offsides': random.randint(0, 1),
                'corners': 0,
                'distance_covered_km': round(random.uniform(10, 13), 2),
                'top_speed_kmh': round(random.uniform(30, 35), 1)
            }
        elif position in ['CAM', 'LM', 'RM', 'LW', 'RW']:
            return {
                'minutes_played': base_minutes,
                'goals': random.choices([0, 1, 2], weights=[0.7, 0.25, 0.05])[0],
                'assists': random.choices([0, 1, 2], weights=[0.5, 0.35, 0.15])[0],
                'shots': random.randint(2, 6),
                'shots_on_target': random.randint(1, 4),
                'passes': random.randint(30, 70),
                'passes_completed': random.randint(24, 60),
                'tackles': random.randint(0, 3),
                'tackles_won': random.randint(0, 2),
                'interceptions': random.randint(0, 3),
                'clearances': random.randint(0, 2),
                'crosses': random.randint(2, 10),
                'crosses_successful': random.randint(1, 5),
                'dribbles': random.randint(3, 10),
                'dribbles_successful': random.randint(1, 6),
                'fouls_committed': random.randint(0, 2),
                'fouls_suffered': random.randint(1, 5),
                'yellow_cards': random.choices([0, 1], weights=[0.85, 0.15])[0],
                'red_cards': random.choices([0, 1], weights=[0.99, 0.01])[0],
                'offsides': random.randint(0, 3),
                'corners': 0,
                'distance_covered_km': round(random.uniform(9, 12), 2),
                'top_speed_kmh': round(random.uniform(33, 37), 1)
            }
        elif position in ['CF', 'ST']:
            return {
                'minutes_played': base_minutes,
                'goals': random.choices([0, 1, 2, 3], weights=[0.5, 0.35, 0.12, 0.03])[0],
                'assists': random.choices([0, 1, 2], weights=[0.6, 0.3, 0.1])[0],
                'shots': random.randint(3, 8),
                'shots_on_target': random.randint(1, 5),
                'passes': random.randint(20, 50),
                'passes_completed': random.randint(15, 42),
                'tackles': random.randint(0, 2),
                'tackles_won': random.randint(0, 1),
                'interceptions': random.randint(0, 2),
                'clearances': random.randint(0, 1),
                'crosses': random.randint(0, 3),
                'crosses_successful': random.randint(0, 2),
                'dribbles': random.randint(2, 8),
                'dribbles_successful': random.randint(1, 5),
                'fouls_committed': random.randint(0, 2),
                'fouls_suffered': random.randint(2, 6),
                'yellow_cards': random.choices([0, 1], weights=[0.9, 0.1])[0],
                'red_cards': random.choices([0, 1], weights=[0.99, 0.01])[0],
                'offsides': random.randint(1, 5),
                'corners': 0,
                'distance_covered_km': round(random.uniform(8, 11), 2),
                'top_speed_kmh': round(random.uniform(32, 36), 1)
            }
        else:
            # Default stats
            return {
                'minutes_played': base_minutes,
                'goals': 0,
                'assists': 0,
                'shots': random.randint(0, 3),
                'shots_on_target': random.randint(0, 2),
                'passes': random.randint(20, 60),
                'passes_completed': random.randint(15, 50),
                'tackles': random.randint(0, 5),
                'tackles_won': random.randint(0, 3),
                'interceptions': random.randint(0, 3),
                'clearances': random.randint(0, 3),
                'crosses': random.randint(0, 3),
                'crosses_successful': random.randint(0, 2),
                'dribbles': random.randint(0, 5),
                'dribbles_successful': random.randint(0, 3),
                'fouls_committed': random.randint(0, 3),
                'fouls_suffered': random.randint(0, 3),
                'yellow_cards': random.choices([0, 1], weights=[0.8, 0.2])[0],
                'red_cards': random.choices([0, 1], weights=[0.98, 0.02])[0],
                'offsides': random.randint(0, 2),
                'corners': 0,
                'distance_covered_km': round(random.uniform(8, 12), 2),
                'top_speed_kmh': round(random.uniform(28, 36), 1)
            }
    
    def generate_team_match_stats(self):
        """Generate team-level statistics for each match"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT match_id, home_team_id, away_team_id FROM matches")
        matches = cursor.fetchall()
        
        for match_id, home_team_id, away_team_id in matches:
            # Generate stats for both teams
            for is_home, team_id in [(True, home_team_id), (False, away_team_id)]:
                # Generate realistic team stats
                possession = random.uniform(30, 70)
                if not is_home:
                    possession = 100 - possession  # Ensure possessions add up to 100%
                
                total_shots = random.randint(8, 25)
                shots_on_target = random.randint(2, min(total_shots, 12))
                shots_off_target = random.randint(0, total_shots - shots_on_target)
                blocked_shots = total_shots - shots_on_target - shots_off_target
                
                total_passes = random.randint(300, 700)
                pass_accuracy = random.uniform(70, 95)
                passes_completed = int(total_passes * pass_accuracy / 100)
                
                stats = {
                    'match_id': match_id,
                    'team_id': team_id,
                    'is_home_team': is_home,
                    'possession_percentage': round(possession, 1),
                    'total_shots': total_shots,
                    'shots_on_target': shots_on_target,
                    'shots_off_target': shots_off_target,
                    'blocked_shots': blocked_shots,
                    'total_passes': total_passes,
                    'passes_completed': passes_completed,
                    'pass_accuracy': round(pass_accuracy, 1),
                    'crosses': random.randint(10, 35),
                    'corners': random.randint(3, 12),
                    'offsides': random.randint(0, 8),
                    'fouls': random.randint(8, 20),
                    'yellow_cards': random.randint(1, 6),
                    'red_cards': random.choices([0, 1], weights=[0.9, 0.1])[0],
                    'saves': random.randint(2, 8),
                    'tackles': random.randint(15, 35),
                    'interceptions': random.randint(10, 25),
                    'clearances': random.randint(15, 40),
                    'distance_covered_km': round(random.uniform(105, 125), 1)
                }
                
                cursor.execute("""
                    INSERT INTO team_match_stats (
                        match_id, team_id, is_home_team, possession_percentage, total_shots,
                        shots_on_target, shots_off_target, blocked_shots, total_passes,
                        passes_completed, pass_accuracy, crosses, corners, offsides, fouls,
                        yellow_cards, red_cards, saves, tackles, interceptions, clearances,
                        distance_covered_km
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (stats['match_id'], stats['team_id'], stats['is_home_team'],
                      stats['possession_percentage'], stats['total_shots'], stats['shots_on_target'],
                      stats['shots_off_target'], stats['blocked_shots'], stats['total_passes'],
                      stats['passes_completed'], stats['pass_accuracy'], stats['crosses'],
                      stats['corners'], stats['offsides'], stats['fouls'], stats['yellow_cards'],
                      stats['red_cards'], stats['saves'], stats['tackles'], stats['interceptions'],
                      stats['clearances'], stats['distance_covered_km']))
        
        self.conn.commit()
        print("Generated team match statistics")
    
    def generate_all_data(self):
        """Generate all synthetic data"""
        print("Starting soccer data generation...")
        
        self.connect_db()
        self.generate_teams()
        self.generate_players()
        self.generate_seasons()
        self.generate_matches()
        self.generate_match_events()
        self.generate_player_match_stats()
        self.generate_team_match_stats()
        
        self.conn.close()
        print(f"Data generation complete! Database saved to: {self.db_path}")

if __name__ == "__main__":
    generator = SoccerDataGenerator()
    generator.generate_all_data()
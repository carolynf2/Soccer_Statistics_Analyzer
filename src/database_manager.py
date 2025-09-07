import sqlite3
import pandas as pd
from pathlib import Path
from contextlib import contextmanager
from typing import List, Dict, Optional, Union
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and provides query methods for soccer statistics"""
    
    def __init__(self, db_path: str = "database/soccer_stats.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self._ensure_database_exists()
    
    def _ensure_database_exists(self):
        """Ensure database and tables exist"""
        if not self.db_path.exists():
            logger.warning(f"Database not found at {self.db_path}. Creating new database.")
            self._create_database()
    
    def _create_database(self):
        """Create database with schema"""
        schema_path = Path("database/schema.sql")
        if schema_path.exists():
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
            
            with sqlite3.connect(self.db_path) as conn:
                conn.executescript(schema_sql)
            logger.info("Database created successfully")
        else:
            logger.error("Schema file not found. Cannot create database.")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def execute_query(self, query: str, params: tuple = None) -> pd.DataFrame:
        """Execute a SELECT query and return results as DataFrame"""
        try:
            with self.get_connection() as conn:
                if params:
                    return pd.read_sql_query(query, conn, params=params)
                else:
                    return pd.read_sql_query(query, conn)
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return pd.DataFrame()
    
    def execute_non_query(self, query: str, params: tuple = None) -> int:
        """Execute INSERT, UPDATE, DELETE queries"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                conn.commit()
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Error executing non-query: {e}")
            return 0
    
    # Team-related queries
    def get_teams(self, league: str = None) -> pd.DataFrame:
        """Get all teams, optionally filtered by league"""
        query = "SELECT * FROM teams"
        params = None
        
        if league:
            query += " WHERE league = ?"
            params = (league,)
        
        return self.execute_query(query, params)
    
    def get_team_by_id(self, team_id: int) -> pd.DataFrame:
        """Get team details by ID"""
        query = "SELECT * FROM teams WHERE team_id = ?"
        return self.execute_query(query, (team_id,))
    
    def get_team_by_name(self, team_name: str) -> pd.DataFrame:
        """Get team details by name"""
        query = "SELECT * FROM teams WHERE team_name = ?"
        return self.execute_query(query, (team_name,))
    
    # Player-related queries
    def get_players(self, team_id: int = None, position: str = None) -> pd.DataFrame:
        """Get players, optionally filtered by team or position"""
        query = """
            SELECT p.*, t.team_name 
            FROM players p 
            JOIN teams t ON p.team_id = t.team_id
        """
        conditions = []
        params = []
        
        if team_id:
            conditions.append("p.team_id = ?")
            params.append(team_id)
        
        if position:
            conditions.append("p.position = ?")
            params.append(position)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        return self.execute_query(query, tuple(params))
    
    def get_player_by_id(self, player_id: int) -> pd.DataFrame:
        """Get player details by ID"""
        query = """
            SELECT p.*, t.team_name 
            FROM players p 
            JOIN teams t ON p.team_id = t.team_id 
            WHERE p.player_id = ?
        """
        return self.execute_query(query, (player_id,))
    
    # Season and match queries
    def get_seasons(self) -> pd.DataFrame:
        """Get all seasons"""
        query = "SELECT * FROM seasons ORDER BY start_date DESC"
        return self.execute_query(query)
    
    def get_matches(self, season_id: int = None, team_id: int = None, 
                   start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """Get matches with optional filters"""
        query = """
            SELECT m.*, 
                   ht.team_name as home_team_name,
                   at.team_name as away_team_name,
                   s.season_name
            FROM matches m
            JOIN teams ht ON m.home_team_id = ht.team_id
            JOIN teams at ON m.away_team_id = at.team_id
            JOIN seasons s ON m.season_id = s.season_id
        """
        conditions = []
        params = []
        
        if season_id:
            conditions.append("m.season_id = ?")
            params.append(season_id)
        
        if team_id:
            conditions.append("(m.home_team_id = ? OR m.away_team_id = ?)")
            params.extend([team_id, team_id])
        
        if start_date:
            conditions.append("m.match_date >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("m.match_date <= ?")
            params.append(end_date)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY m.match_date DESC"
        
        return self.execute_query(query, tuple(params))
    
    def get_match_details(self, match_id: int) -> pd.DataFrame:
        """Get detailed match information"""
        query = """
            SELECT m.*,
                   ht.team_name as home_team_name,
                   at.team_name as away_team_name,
                   s.season_name,
                   htms.possession_percentage as home_possession,
                   atms.possession_percentage as away_possession,
                   htms.total_shots as home_shots,
                   atms.total_shots as away_shots
            FROM matches m
            JOIN teams ht ON m.home_team_id = ht.team_id
            JOIN teams at ON m.away_team_id = at.team_id
            JOIN seasons s ON m.season_id = s.season_id
            LEFT JOIN team_match_stats htms ON m.match_id = htms.match_id AND htms.team_id = m.home_team_id
            LEFT JOIN team_match_stats atms ON m.match_id = atms.match_id AND atms.team_id = m.away_team_id
            WHERE m.match_id = ?
        """
        return self.execute_query(query, (match_id,))
    
    # Statistics queries
    def get_player_season_stats(self, season_id: int = None, 
                               team_id: int = None, position: str = None) -> pd.DataFrame:
        """Get player season statistics from view"""
        query = "SELECT * FROM player_season_stats"
        conditions = []
        params = []
        
        if season_id:
            # Need to join with seasons to filter by season_id
            query = """
                SELECT pss.* 
                FROM player_season_stats pss
                JOIN seasons s ON pss.season_name = s.season_name
            """
            conditions.append("s.season_id = ?")
            params.append(season_id)
        
        if team_id:
            # Need to join with teams to filter by team_id
            if "JOIN seasons s" not in query:
                query = """
                    SELECT pss.* 
                    FROM player_season_stats pss
                    JOIN teams t ON pss.team_name = t.team_name
                """
            else:
                query = query.replace("JOIN seasons s", "JOIN seasons s ON pss.season_name = s.season_name JOIN teams t ON pss.team_name = t.team_name")
            conditions.append("t.team_id = ?")
            params.append(team_id)
        
        if position:
            conditions.append("pss.position = ?")
            params.append(position)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY pss.total_goals DESC, pss.total_assists DESC"
        
        return self.execute_query(query, tuple(params))
    
    def get_team_season_stats(self, season_id: int = None) -> pd.DataFrame:
        """Get team season statistics from view"""
        query = "SELECT * FROM team_season_stats"
        params = None
        
        if season_id:
            query = """
                SELECT tss.* 
                FROM team_season_stats tss
                JOIN seasons s ON tss.season_name = s.season_name
                WHERE s.season_id = ?
            """
            params = (season_id,)
        
        query += " ORDER BY points DESC, goal_difference DESC"
        
        return self.execute_query(query, params)
    
    def get_player_match_stats(self, player_id: int = None, match_id: int = None,
                              team_id: int = None, limit: int = 50) -> pd.DataFrame:
        """Get player match statistics"""
        query = """
            SELECT pms.*, 
                   p.first_name, p.last_name, p.position,
                   t.team_name,
                   m.match_date,
                   ht.team_name as home_team,
                   at.team_name as away_team,
                   m.home_score, m.away_score
            FROM player_match_stats pms
            JOIN players p ON pms.player_id = p.player_id
            JOIN teams t ON pms.team_id = t.team_id
            JOIN matches m ON pms.match_id = m.match_id
            JOIN teams ht ON m.home_team_id = ht.team_id
            JOIN teams at ON m.away_team_id = at.team_id
        """
        conditions = []
        params = []
        
        if player_id:
            conditions.append("pms.player_id = ?")
            params.append(player_id)
        
        if match_id:
            conditions.append("pms.match_id = ?")
            params.append(match_id)
        
        if team_id:
            conditions.append("pms.team_id = ?")
            params.append(team_id)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY m.match_date DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        return self.execute_query(query, tuple(params))
    
    def get_team_match_stats(self, team_id: int = None, match_id: int = None,
                            season_id: int = None, limit: int = 50) -> pd.DataFrame:
        """Get team match statistics"""
        query = """
            SELECT tms.*, 
                   t.team_name,
                   m.match_date,
                   m.home_score, m.away_score,
                   ht.team_name as home_team,
                   at.team_name as away_team
            FROM team_match_stats tms
            JOIN teams t ON tms.team_id = t.team_id
            JOIN matches m ON tms.match_id = m.match_id
            JOIN teams ht ON m.home_team_id = ht.team_id
            JOIN teams at ON m.away_team_id = at.team_id
        """
        conditions = []
        params = []
        
        if team_id:
            conditions.append("tms.team_id = ?")
            params.append(team_id)
        
        if match_id:
            conditions.append("tms.match_id = ?")
            params.append(match_id)
        
        if season_id:
            conditions.append("m.season_id = ?")
            params.append(season_id)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY m.match_date DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        return self.execute_query(query, tuple(params))
    
    def get_match_events(self, match_id: int = None, player_id: int = None,
                        event_type: str = None, limit: int = 100) -> pd.DataFrame:
        """Get match events"""
        query = """
            SELECT me.*, 
                   p.first_name, p.last_name,
                   t.team_name,
                   m.match_date
            FROM match_events me
            JOIN players p ON me.player_id = p.player_id
            JOIN teams t ON me.team_id = t.team_id
            JOIN matches m ON me.match_id = m.match_id
        """
        conditions = []
        params = []
        
        if match_id:
            conditions.append("me.match_id = ?")
            params.append(match_id)
        
        if player_id:
            conditions.append("me.player_id = ?")
            params.append(player_id)
        
        if event_type:
            conditions.append("me.event_type = ?")
            params.append(event_type)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY m.match_date DESC, me.minute ASC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        return self.execute_query(query, tuple(params))
    
    # Advanced analytics queries
    def get_top_scorers(self, season_id: int = None, team_id: int = None, 
                       position: str = None, limit: int = 10) -> pd.DataFrame:
        """Get top goal scorers"""
        query = """
            SELECT p.first_name, p.last_name, p.position,
                   t.team_name,
                   SUM(pms.goals) as total_goals,
                   COUNT(pms.match_id) as matches_played,
                   ROUND(SUM(pms.goals) * 1.0 / COUNT(pms.match_id), 2) as goals_per_match
            FROM player_match_stats pms
            JOIN players p ON pms.player_id = p.player_id
            JOIN teams t ON pms.team_id = t.team_id
            JOIN matches m ON pms.match_id = m.match_id
        """
        conditions = ["pms.minutes_played > 0"]  # Only players who actually played
        params = []
        
        if season_id:
            conditions.append("m.season_id = ?")
            params.append(season_id)
        
        if team_id:
            conditions.append("pms.team_id = ?")
            params.append(team_id)
        
        if position:
            conditions.append("p.position = ?")
            params.append(position)
        
        query += " WHERE " + " AND ".join(conditions)
        query += " GROUP BY p.player_id"
        query += " HAVING SUM(pms.goals) > 0"
        query += " ORDER BY total_goals DESC, goals_per_match DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        return self.execute_query(query, tuple(params))
    
    def get_league_table(self, season_id: int) -> pd.DataFrame:
        """Get league table for a season"""
        query = """
            SELECT 
                ROW_NUMBER() OVER (ORDER BY points DESC, goal_difference DESC, goals_for DESC) as position,
                team_name,
                matches_played,
                wins,
                draws,
                losses,
                goals_for,
                goals_against,
                goal_difference,
                points
            FROM team_season_stats tss
            JOIN seasons s ON tss.season_name = s.season_name
            WHERE s.season_id = ?
            ORDER BY points DESC, goal_difference DESC, goals_for DESC
        """
        return self.execute_query(query, (season_id,))
    
    def get_head_to_head(self, team1_id: int, team2_id: int, 
                        season_id: int = None) -> pd.DataFrame:
        """Get head-to-head record between two teams"""
        query = """
            SELECT m.match_date,
                   ht.team_name as home_team,
                   at.team_name as away_team,
                   m.home_score,
                   m.away_score,
                   CASE 
                       WHEN (m.home_team_id = ? AND m.home_score > m.away_score) OR
                            (m.away_team_id = ? AND m.away_score > m.home_score) THEN ?
                       WHEN (m.home_team_id = ? AND m.home_score > m.away_score) OR
                            (m.away_team_id = ? AND m.away_score > m.home_score) THEN ?
                       ELSE 'Draw'
                   END as result
            FROM matches m
            JOIN teams ht ON m.home_team_id = ht.team_id
            JOIN teams at ON m.away_team_id = at.team_id
            WHERE ((m.home_team_id = ? AND m.away_team_id = ?) OR
                   (m.home_team_id = ? AND m.away_team_id = ?))
        """
        params = [team1_id, team1_id, 'Team1', team2_id, team2_id, 'Team2', 
                 team1_id, team2_id, team2_id, team1_id]
        
        if season_id:
            query += " AND m.season_id = ?"
            params.append(season_id)
        
        query += " ORDER BY m.match_date DESC"
        
        return self.execute_query(query, tuple(params))
    
    def get_database_stats(self) -> Dict[str, int]:
        """Get basic database statistics"""
        stats = {}
        
        tables = ['teams', 'players', 'seasons', 'matches', 'match_events', 
                 'player_match_stats', 'team_match_stats']
        
        for table in tables:
            result = self.execute_query(f"SELECT COUNT(*) as count FROM {table}")
            stats[table] = result['count'].iloc[0] if not result.empty else 0
        
        return stats
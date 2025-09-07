-- Soccer Statistics Database Schema
-- Created for Soccer Statistics Analyzer

-- Teams table
CREATE TABLE IF NOT EXISTS teams (
    team_id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_name VARCHAR(100) NOT NULL UNIQUE,
    city VARCHAR(100) NOT NULL,
    founded_year INTEGER,
    stadium VARCHAR(100),
    stadium_capacity INTEGER,
    league VARCHAR(50) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Players table
CREATE TABLE IF NOT EXISTS players (
    player_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    team_id INTEGER,
    position VARCHAR(20) NOT NULL,
    jersey_number INTEGER,
    birth_date DATE,
    nationality VARCHAR(50),
    height_cm INTEGER,
    weight_kg INTEGER,
    market_value_euros INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    UNIQUE(team_id, jersey_number)
);

-- Seasons table
CREATE TABLE IF NOT EXISTS seasons (
    season_id INTEGER PRIMARY KEY AUTOINCREMENT,
    season_name VARCHAR(20) NOT NULL UNIQUE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    league VARCHAR(50) NOT NULL
);

-- Matches table
CREATE TABLE IF NOT EXISTS matches (
    match_id INTEGER PRIMARY KEY AUTOINCREMENT,
    season_id INTEGER NOT NULL,
    home_team_id INTEGER NOT NULL,
    away_team_id INTEGER NOT NULL,
    match_date DATE NOT NULL,
    match_time TIME,
    stadium VARCHAR(100),
    attendance INTEGER,
    referee VARCHAR(100),
    weather_conditions VARCHAR(50),
    temperature_celsius INTEGER,
    home_score INTEGER DEFAULT 0,
    away_score INTEGER DEFAULT 0,
    match_status VARCHAR(20) DEFAULT 'completed',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (season_id) REFERENCES seasons(season_id),
    FOREIGN KEY (home_team_id) REFERENCES teams(team_id),
    FOREIGN KEY (away_team_id) REFERENCES teams(team_id),
    CHECK (home_team_id != away_team_id)
);

-- Match Events table
CREATE TABLE IF NOT EXISTS match_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER NOT NULL,
    player_id INTEGER,
    team_id INTEGER NOT NULL,
    event_type VARCHAR(50) NOT NULL, -- goal, assist, yellow_card, red_card, substitution, etc.
    minute INTEGER NOT NULL,
    additional_time INTEGER DEFAULT 0,
    description TEXT,
    x_coordinate REAL, -- Field position (0-100)
    y_coordinate REAL, -- Field position (0-100)
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES matches(match_id),
    FOREIGN KEY (player_id) REFERENCES players(player_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id)
);

-- Player Statistics per Match
CREATE TABLE IF NOT EXISTS player_match_stats (
    stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER NOT NULL,
    player_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    minutes_played INTEGER DEFAULT 0,
    goals INTEGER DEFAULT 0,
    assists INTEGER DEFAULT 0,
    shots INTEGER DEFAULT 0,
    shots_on_target INTEGER DEFAULT 0,
    passes INTEGER DEFAULT 0,
    passes_completed INTEGER DEFAULT 0,
    tackles INTEGER DEFAULT 0,
    tackles_won INTEGER DEFAULT 0,
    interceptions INTEGER DEFAULT 0,
    clearances INTEGER DEFAULT 0,
    crosses INTEGER DEFAULT 0,
    crosses_successful INTEGER DEFAULT 0,
    dribbles INTEGER DEFAULT 0,
    dribbles_successful INTEGER DEFAULT 0,
    fouls_committed INTEGER DEFAULT 0,
    fouls_suffered INTEGER DEFAULT 0,
    yellow_cards INTEGER DEFAULT 0,
    red_cards INTEGER DEFAULT 0,
    offsides INTEGER DEFAULT 0,
    corners INTEGER DEFAULT 0,
    distance_covered_km REAL DEFAULT 0,
    top_speed_kmh REAL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES matches(match_id),
    FOREIGN KEY (player_id) REFERENCES players(player_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    UNIQUE(match_id, player_id)
);

-- Team Statistics per Match
CREATE TABLE IF NOT EXISTS team_match_stats (
    stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    is_home_team BOOLEAN NOT NULL,
    possession_percentage REAL DEFAULT 0,
    total_shots INTEGER DEFAULT 0,
    shots_on_target INTEGER DEFAULT 0,
    shots_off_target INTEGER DEFAULT 0,
    blocked_shots INTEGER DEFAULT 0,
    total_passes INTEGER DEFAULT 0,
    passes_completed INTEGER DEFAULT 0,
    pass_accuracy REAL DEFAULT 0,
    crosses INTEGER DEFAULT 0,
    corners INTEGER DEFAULT 0,
    offsides INTEGER DEFAULT 0,
    fouls INTEGER DEFAULT 0,
    yellow_cards INTEGER DEFAULT 0,
    red_cards INTEGER DEFAULT 0,
    saves INTEGER DEFAULT 0,
    tackles INTEGER DEFAULT 0,
    interceptions INTEGER DEFAULT 0,
    clearances INTEGER DEFAULT 0,
    distance_covered_km REAL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES matches(match_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    UNIQUE(match_id, team_id)
);

-- Indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_players_team_id ON players(team_id);
CREATE INDEX IF NOT EXISTS idx_players_position ON players(position);
CREATE INDEX IF NOT EXISTS idx_matches_date ON matches(match_date);
CREATE INDEX IF NOT EXISTS idx_matches_home_team ON matches(home_team_id);
CREATE INDEX IF NOT EXISTS idx_matches_away_team ON matches(away_team_id);
CREATE INDEX IF NOT EXISTS idx_matches_season ON matches(season_id);
CREATE INDEX IF NOT EXISTS idx_events_match_id ON match_events(match_id);
CREATE INDEX IF NOT EXISTS idx_events_player_id ON match_events(player_id);
CREATE INDEX IF NOT EXISTS idx_events_type ON match_events(event_type);
CREATE INDEX IF NOT EXISTS idx_player_stats_match ON player_match_stats(match_id);
CREATE INDEX IF NOT EXISTS idx_player_stats_player ON player_match_stats(player_id);
CREATE INDEX IF NOT EXISTS idx_team_stats_match ON team_match_stats(match_id);
CREATE INDEX IF NOT EXISTS idx_team_stats_team ON team_match_stats(team_id);

-- Views for commonly used queries

-- Player season statistics
CREATE VIEW IF NOT EXISTS player_season_stats AS
SELECT 
    p.player_id,
    p.first_name,
    p.last_name,
    p.position,
    t.team_name,
    s.season_name,
    COUNT(pms.match_id) as matches_played,
    SUM(pms.minutes_played) as total_minutes,
    SUM(pms.goals) as total_goals,
    SUM(pms.assists) as total_assists,
    SUM(pms.shots) as total_shots,
    SUM(pms.shots_on_target) as total_shots_on_target,
    SUM(pms.passes_completed) as total_passes_completed,
    SUM(pms.passes) as total_passes,
    ROUND(AVG(CASE WHEN pms.passes > 0 THEN (pms.passes_completed * 100.0 / pms.passes) ELSE 0 END), 2) as avg_pass_accuracy,
    SUM(pms.tackles_won) as total_tackles_won,
    SUM(pms.tackles) as total_tackles,
    SUM(pms.interceptions) as total_interceptions,
    SUM(pms.yellow_cards) as total_yellow_cards,
    SUM(pms.red_cards) as total_red_cards,
    ROUND(AVG(pms.distance_covered_km), 2) as avg_distance_covered,
    MAX(pms.top_speed_kmh) as max_speed
FROM players p
JOIN teams t ON p.team_id = t.team_id
JOIN player_match_stats pms ON p.player_id = pms.player_id
JOIN matches m ON pms.match_id = m.match_id
JOIN seasons s ON m.season_id = s.season_id
GROUP BY p.player_id, s.season_id;

-- Team season statistics
CREATE VIEW IF NOT EXISTS team_season_stats AS
SELECT 
    t.team_id,
    t.team_name,
    s.season_name,
    COUNT(m.match_id) as matches_played,
    SUM(CASE WHEN (m.home_team_id = t.team_id AND m.home_score > m.away_score) OR 
                  (m.away_team_id = t.team_id AND m.away_score > m.home_score) THEN 1 ELSE 0 END) as wins,
    SUM(CASE WHEN m.home_score = m.away_score THEN 1 ELSE 0 END) as draws,
    SUM(CASE WHEN (m.home_team_id = t.team_id AND m.home_score < m.away_score) OR 
                  (m.away_team_id = t.team_id AND m.away_score < m.home_score) THEN 1 ELSE 0 END) as losses,
    SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE m.away_score END) as goals_for,
    SUM(CASE WHEN m.home_team_id = t.team_id THEN m.away_score ELSE m.home_score END) as goals_against,
    (SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE m.away_score END) - 
     SUM(CASE WHEN m.home_team_id = t.team_id THEN m.away_score ELSE m.home_score END)) as goal_difference,
    (SUM(CASE WHEN (m.home_team_id = t.team_id AND m.home_score > m.away_score) OR 
                   (m.away_team_id = t.team_id AND m.away_score > m.home_score) THEN 3 
              WHEN m.home_score = m.away_score THEN 1 ELSE 0 END)) as points,
    ROUND(AVG(tms.possession_percentage), 2) as avg_possession,
    SUM(tms.total_shots) as total_shots,
    SUM(tms.shots_on_target) as total_shots_on_target,
    ROUND(AVG(tms.pass_accuracy), 2) as avg_pass_accuracy
FROM teams t
JOIN matches m ON t.team_id = m.home_team_id OR t.team_id = m.away_team_id
JOIN seasons s ON m.season_id = s.season_id
JOIN team_match_stats tms ON m.match_id = tms.match_id AND t.team_id = tms.team_id
GROUP BY t.team_id, s.season_id;
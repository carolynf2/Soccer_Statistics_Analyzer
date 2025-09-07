# Soccer Statistics Analyzer

A comprehensive Python application for analyzing soccer/football statistics using SQL databases and synthetic data generation. Features advanced statistical analysis, data visualization, and an interactive command-line interface.

## 🚀 Features

- **Comprehensive Database Schema**: Detailed soccer statistics including teams, players, matches, events, and performance metrics
- **Synthetic Data Generation**: Creates realistic soccer data for testing and demonstration
- **Advanced Analytics**: Player performance analysis, team statistics, match analysis, and league insights
- **Rich Visualizations**: Interactive charts, radar plots, league tables, and match timelines
- **CLI Interface**: Easy-to-use command-line tool for data exploration
- **Export Capabilities**: Save visualizations and analysis reports

## 📋 Requirements

- Python 3.8+
- SQLite3 (included with Python)
- Required Python packages (see requirements.txt)

## 🛠 Installation

1. **Clone or download the project**:
   ```bash
   git clone <repository-url>
   cd soccer-stats-analyzer
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up the database with synthetic data**:
   ```bash
   python main.py setup
   ```

## 🎮 Quick Start

### Run the Demo
```bash
python main.py demo
```

### Check Database Status
```bash
python main.py status
```

### View Available Commands
```bash
python main.py --help
```

## 📊 Usage Examples

### Team Analysis
```bash
# List all teams
python main.py teams

# Analyze a specific team (with visualizations)
python main.py team 1 --save-viz

# View league table for season 1
python main.py league 1 --save-viz
```

### Player Analysis
```bash
# List all players
python main.py players

# List players from a specific team
python main.py players --team-id 1

# Analyze a specific player
python main.py player 1 --save-viz

# Compare multiple players
python main.py compare 1 5 10 --save-viz
```

### Match Analysis
```bash
# Analyze a specific match
python main.py match 1 --save-viz
```

### League Statistics
```bash
# Show top scorers
python main.py scorers --limit 10

# Show league table for season 1
python main.py league 1
```

## 🗂 Project Structure

```
soccer-stats-analyzer/
├── main.py                     # Main CLI application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── database/
│   ├── schema.sql             # Database schema
│   └── soccer_stats.db        # SQLite database (created after setup)
├── data/
│   └── data_generator.py      # Synthetic data generation
├── src/
│   ├── __init__.py
│   ├── database_manager.py    # Database operations
│   ├── statistics_analyzer.py # Statistical analysis
│   └── visualizer.py          # Data visualization
├── outputs/
│   └── visualizations/        # Generated charts and plots
└── tests/
    └── test_analyzer.py       # Unit tests
```

## 📈 Database Schema

The application uses a comprehensive SQLite database with the following main tables:

- **teams**: Team information (name, league, stadium, etc.)
- **players**: Player details (name, position, team, physical stats)
- **seasons**: Season information
- **matches**: Match details and scores
- **match_events**: Goals, cards, substitutions, etc.
- **player_match_stats**: Detailed player performance per match
- **team_match_stats**: Team-level statistics per match

## 🎯 Analysis Features

### Player Analysis
- Performance metrics (goals, assists, shots, passes)
- Shooting accuracy and conversion rates
- Defensive statistics (tackles, interceptions)
- Physical data (distance covered, top speed)
- Form analysis and trend identification
- Position-based comparisons

### Team Analysis
- League standings and points analysis
- Home vs away performance breakdown
- Attack and defense statistics
- Form analysis (recent match results)
- Head-to-head records

### Match Analysis
- Detailed match statistics
- Event timeline visualization
- Team performance comparison
- Player ratings and standout performances

### League Insights
- Complete league tables
- Top scorers and assist leaders
- Statistical leaders by category
- Season trends and patterns

## 📊 Visualization Types

- **Radar Charts**: Player performance across multiple metrics
- **Bar Charts**: Statistical comparisons and rankings
- **Timeline Plots**: Match events and goal timelines
- **Interactive Tables**: League standings and statistics
- **Pie Charts**: Possession and other percentage data
- **Dashboard Views**: Comprehensive season summaries

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

Run specific tests:
```bash
python -m pytest tests/test_analyzer.py -v
```

## 📁 Output Files

The application generates various output files:

- **Visualizations**: Saved in `outputs/visualizations/`
- **Database**: SQLite file in `database/soccer_stats.db`
- **Logs**: Application logs for debugging

## 🎨 Customization

### Adding New Analysis Types
1. Extend the `StatisticsAnalyzer` class in `src/statistics_analyzer.py`
2. Add corresponding visualization methods in `src/visualizer.py`
3. Update CLI commands in `main.py`

### Custom Data Sources
1. Modify the `data_generator.py` to accept external data
2. Update database schema if needed
3. Adjust analysis methods for new data structure

### Styling Visualizations
- Customize colors in `SoccerVisualizer` class
- Modify chart styles and themes
- Add new chart types using matplotlib or plotly

## 🔧 Configuration

The application can be configured by modifying:
- Database path in `DatabaseManager`
- Visualization styles in `SoccerVisualizer`
- Data generation parameters in `SoccerDataGenerator`

## 📋 Command Reference

| Command | Description | Options |
|---------|-------------|---------|
| `setup` | Generate synthetic data | None |
| `status` | Show database statistics | None |
| `demo` | Run demonstration | None |
| `teams` | List teams | `--league` |
| `players` | List players | `--team-id`, `--position` |
| `player <id>` | Analyze player | `--season-id`, `--save-viz` |
| `team <id>` | Analyze team | `--season-id`, `--save-viz` |
| `match <id>` | Analyze match | `--save-viz` |
| `league <season>` | Show league table | `--save-viz` |
| `scorers` | Top scorers | `--season-id`, `--limit` |
| `compare <ids>` | Compare players | `--season-id`, `--save-viz` |

## 🎯 Sample Queries

The application supports complex SQL queries through the database manager. Example queries are available in the source code for:

- Player season statistics
- Team performance metrics
- Head-to-head records
- League standings calculations
- Top performers by category

## 🔍 Troubleshooting

### Common Issues

**Database not found:**
```bash
python main.py setup
```

**Missing dependencies:**
```bash
pip install -r requirements.txt
```

**Visualization errors:**
- Ensure matplotlib and plotly are installed
- Check if output directory exists and is writable

**Performance issues:**
- Database indexes are created automatically
- Consider limiting query results for large datasets

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with Python, SQLite, pandas, matplotlib, and plotly
- Inspired by real soccer statistics and analytics
- Uses Faker library for realistic synthetic data generation

## 📞 Support

For issues, questions, or contributions:
1. Check the troubleshooting section
2. Review existing issues
3. Create a new issue with detailed information
4. Include sample commands and error messages

---

**Happy analyzing! ⚽📊**
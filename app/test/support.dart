Map<String, dynamic> matchJson({
  String kickoff = '2026-12-12T15:00:00Z',
  String home = 'Fulham',
  String away = 'Brentford',
}) => {
  'kickoff': kickoff,
  'home': home,
  'away': away,
  'probabilities': {'home': 0.33, 'draw': 0.27, 'away': 0.40},
  'most_likely': 'away',
  'confidence': 'medium',
  'expected_goals': {'home': 1.18, 'away': 1.37},
  'markets': {
    'over_1_5': 0.72,
    'over_2_5': 0.46,
    'over_3_5': 0.25,
    'btts': 0.52,
    'home_clean_sheet': 0.25,
    'away_clean_sheet': 0.31,
    'top_scorelines': [
      {'score': '1-1', 'prob': 0.129},
    ],
  },
  'weather': {'temp': 6.5, 'precip': 0.0, 'wind': 2.5},
  'bookmaker_probabilities': {'home': 0.33, 'draw': 0.27, 'away': 0.40},
  'factors': [
    {'factor': 'Home advantage', 'favours': home, 'detail': 'At home'},
  ],
};

Map<String, dynamic> fileJson(
  List<Map<String, dynamic>> matches, {
  String league = 'Premier League',
}) => {
  'league': league,
  'generated_at': '2026-12-12T09:21:57.571836+00:00',
  'disclaimer': 'Probabilities, not guarantees.',
  'model_track_record': <String, dynamic>{
    'n': 900,
    'accuracy': 0.511,
    'log_loss': 1.0004,
    'brier': 0.5994,
    'rps': 0.2025,
    'bookmakers': {'n': 900, 'accuracy': 0.49, 'log_loss': 1.0017},
    'most_common_result': {'n': 900, 'accuracy': 0.418, 'log_loss': 1.0809},
    'reliability': [
      {'bucket': '50-65%', 'n': 311, 'predicted': 0.57, 'actual': 0.518},
    ],
    'seasons': [
      {'season': '2025/26', 'n': 380, 'accuracy': 0.534},
    ],
  },
  'blend_weights': {'gbm': 0.2, 'logit': 0.0, 'dc': 0.2, 'market': 0.6},
  'predictions': matches,
};

/// Typed view of the engine's predictions.json.
///
/// Parsing is strict about fields the app needs: a malformed file throws a
/// [FormatException], so the repository can fall back to the last good copy.
library;

class PredictionsFile {
  const PredictionsFile({
    required this.league,
    required this.generatedAt,
    required this.disclaimer,
    required this.trackRecord,
    required this.predictions,
  });

  factory PredictionsFile.fromJson(Map<String, dynamic> json) {
    try {
      return PredictionsFile(
        league: json['league'] as String,
        generatedAt: _utc(json['generated_at'] as String),
        disclaimer: json['disclaimer'] as String,
        trackRecord: TrackRecord.fromJson(_map(json['model_track_record'])),
        predictions: _list(json['predictions'], MatchPrediction.fromJson),
      );
    } on TypeError catch (e) {
      throw FormatException('Unexpected predictions.json structure: $e');
    }
  }

  final String league;
  final DateTime generatedAt;
  final String disclaimer;
  final TrackRecord trackRecord;
  final List<MatchPrediction> predictions;
}

/// How the model did when tested on past seasons.
class TrackRecord {
  const TrackRecord({
    required this.model,
    required this.bookmakers,
    required this.mostCommonResult,
    required this.reliability,
    required this.seasons,
  });

  factory TrackRecord.fromJson(Map<String, dynamic> json) {
    final bookmakers = json['bookmakers'];
    return TrackRecord(
      model: Metrics.fromJson(json),
      bookmakers: bookmakers == null
          ? null
          : Metrics.fromJson(_map(bookmakers)),
      mostCommonResult: Metrics.fromJson(_map(json['most_common_result'])),
      reliability: _list(json['reliability'], ReliabilityBucket.fromJson),
      seasons: _list(json['seasons'], SeasonAccuracy.fromJson),
    );
  }

  final Metrics model;

  /// Null when the engine had no odds for the tested matches.
  final Metrics? bookmakers;
  final Metrics mostCommonResult;
  final List<ReliabilityBucket> reliability;
  final List<SeasonAccuracy> seasons;
}

class Metrics {
  const Metrics({
    required this.matches,
    required this.accuracy,
    required this.logLoss,
  });

  factory Metrics.fromJson(Map<String, dynamic> json) => Metrics(
    matches: json['n'] as int,
    accuracy: _double(json['accuracy']),
    logLoss: _double(json['log_loss']),
  );

  final int matches;
  final double accuracy;
  final double logLoss;
}

/// Predictions with similar chances, and how often they came true.
/// Each match counts three times: home win, draw and away win.
class ReliabilityBucket {
  const ReliabilityBucket({
    required this.count,
    required this.predicted,
    required this.actual,
  });

  factory ReliabilityBucket.fromJson(Map<String, dynamic> json) =>
      ReliabilityBucket(
        count: json['n'] as int,
        predicted: _double(json['predicted']),
        actual: _double(json['actual']),
      );

  final int count;
  final double predicted;
  final double actual;
}

class SeasonAccuracy {
  const SeasonAccuracy({
    required this.season,
    required this.matches,
    required this.accuracy,
  });

  factory SeasonAccuracy.fromJson(Map<String, dynamic> json) => SeasonAccuracy(
    season: json['season'] as String,
    matches: json['n'] as int,
    accuracy: _double(json['accuracy']),
  );

  final String season;
  final int matches;
  final double accuracy;
}

class MatchPrediction {
  const MatchPrediction({
    required this.kickoff,
    required this.home,
    required this.away,
    required this.probabilities,
    required this.mostLikely,
    required this.confidence,
    required this.expectedGoals,
    required this.markets,
    required this.weather,
    required this.bookmakerProbabilities,
    required this.factors,
  });

  factory MatchPrediction.fromJson(Map<String, dynamic> json) {
    final bookmaker = json['bookmaker_probabilities'];
    return MatchPrediction(
      kickoff: _utc(json['kickoff'] as String),
      home: json['home'] as String,
      away: json['away'] as String,
      probabilities: OutcomeProbabilities.fromJson(_map(json['probabilities'])),
      mostLikely: Outcome.parse(json['most_likely'] as String),
      confidence: Confidence.parse(json['confidence'] as String),
      expectedGoals: ExpectedGoals.fromJson(_map(json['expected_goals'])),
      markets: Markets.fromJson(_map(json['markets'])),
      weather: Weather.fromJson(_map(json['weather'])),
      bookmakerProbabilities: bookmaker == null
          ? null
          : OutcomeProbabilities.fromJson(_map(bookmaker)),
      factors: _list(json['factors'], Factor.fromJson),
    );
  }

  /// Always UTC. Call `toLocal()` for display.
  final DateTime kickoff;
  final String home;
  final String away;
  final OutcomeProbabilities probabilities;
  final Outcome mostLikely;
  final Confidence confidence;
  final ExpectedGoals expectedGoals;
  final Markets markets;
  final Weather weather;

  /// Null when the engine had no odds for this match.
  final OutcomeProbabilities? bookmakerProbabilities;
  final List<Factor> factors;
}

enum Outcome {
  home,
  draw,
  away;

  static Outcome parse(String value) => values.firstWhere(
    (o) => o.name == value,
    orElse: () => throw FormatException('Unknown outcome "$value"'),
  );
}

enum Confidence {
  high('High confidence'),
  medium('Medium confidence'),
  low('Close match');

  const Confidence(this.label);

  final String label;

  /// The engine writes "high", "medium" or "low (close match)".
  static Confidence parse(String value) => values.firstWhere(
    (c) => value.startsWith(c.name),
    orElse: () => throw FormatException('Unknown confidence "$value"'),
  );
}

class OutcomeProbabilities {
  const OutcomeProbabilities({
    required this.home,
    required this.draw,
    required this.away,
  });

  factory OutcomeProbabilities.fromJson(Map<String, dynamic> json) =>
      OutcomeProbabilities(
        home: _double(json['home']),
        draw: _double(json['draw']),
        away: _double(json['away']),
      );

  final double home;
  final double draw;
  final double away;

  /// Whole percentages that always add up to 100 (largest remainder method).
  ({int home, int draw, int away}) get percentages {
    final total = home + draw + away;
    final exact = [
      for (final p in [home, draw, away]) p / total * 100,
    ];
    final result = [for (final e in exact) e.floor()];
    final byRemainder = [0, 1, 2]
      ..sort((a, b) => (exact[b] - result[b]).compareTo(exact[a] - result[a]));
    final missing = 100 - result.reduce((a, b) => a + b);
    for (final i in byRemainder.take(missing)) {
      result[i]++;
    }
    return (home: result[0], draw: result[1], away: result[2]);
  }
}

class ExpectedGoals {
  const ExpectedGoals({required this.home, required this.away});

  factory ExpectedGoals.fromJson(Map<String, dynamic> json) =>
      ExpectedGoals(home: _double(json['home']), away: _double(json['away']));

  final double home;
  final double away;
}

class Markets {
  const Markets({
    required this.over15,
    required this.over25,
    required this.over35,
    required this.bothTeamsToScore,
    required this.homeCleanSheet,
    required this.awayCleanSheet,
    required this.topScorelines,
  });

  factory Markets.fromJson(Map<String, dynamic> json) => Markets(
    over15: _double(json['over_1_5']),
    over25: _double(json['over_2_5']),
    over35: _double(json['over_3_5']),
    bothTeamsToScore: _double(json['btts']),
    homeCleanSheet: _double(json['home_clean_sheet']),
    awayCleanSheet: _double(json['away_clean_sheet']),
    topScorelines: _list(json['top_scorelines'], Scoreline.fromJson),
  );

  final double over15;
  final double over25;
  final double over35;
  final double bothTeamsToScore;
  final double homeCleanSheet;
  final double awayCleanSheet;
  final List<Scoreline> topScorelines;
}

class Scoreline {
  const Scoreline({required this.score, required this.probability});

  factory Scoreline.fromJson(Map<String, dynamic> json) => Scoreline(
    score: json['score'] as String,
    probability: _double(json['prob']),
  );

  final String score;
  final double probability;
}

/// Forecast at kickoff. Each value is null when no forecast was available.
class Weather {
  const Weather({this.temperatureC, this.rainMm, this.windKmh});

  factory Weather.fromJson(Map<String, dynamic> json) => Weather(
    temperatureC: _doubleOrNull(json['temp']),
    rainMm: _doubleOrNull(json['precip']),
    windKmh: _doubleOrNull(json['wind']),
  );

  final double? temperatureC;
  final double? rainMm;
  final double? windKmh;
}

class Factor {
  const Factor({
    required this.name,
    required this.favours,
    required this.detail,
  });

  factory Factor.fromJson(Map<String, dynamic> json) => Factor(
    name: json['factor'] as String,
    favours: json['favours'] as String,
    detail: json['detail'] as String,
  );

  final String name;

  /// A team name, or "fewer goals" / "-" when the factor favours neither team.
  final String favours;
  final String detail;
}

Map<String, dynamic> _map(Object? value) => value as Map<String, dynamic>;

List<T> _list<T>(Object? value, T Function(Map<String, dynamic>) parse) =>
    List.unmodifiable((value as List<dynamic>).map((e) => parse(_map(e))));

double _double(Object? value) => (value as num).toDouble();

double? _doubleOrNull(Object? value) => (value as num?)?.toDouble();

/// Rejects times without a UTC offset: Dart would silently read them as local.
DateTime _utc(String value) {
  final parsed = DateTime.parse(value);
  if (!parsed.isUtc) {
    throw FormatException('Expected a UTC time, got "$value"');
  }
  return parsed;
}

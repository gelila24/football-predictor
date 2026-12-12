import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:football_predictor/data/models.dart';

import 'support.dart';

void main() {
  for (final path in [
    '../sample_predictions.json',
    'assets/predictions.json',
  ]) {
    test('parses $path', () {
      final json = jsonDecode(File(path).readAsStringSync());
      final file = PredictionsFile.fromJson(json as Map<String, dynamic>);
      expect(file.predictions, isNotEmpty);
      for (final m in file.predictions) {
        expect(m.kickoff.isUtc, isTrue);
        final p = m.probabilities;
        expect(p.home + p.draw + p.away, closeTo(1, 0.001));
        expect(m.factors, isNotEmpty);
        expect(m.markets.topScorelines, isNotEmpty);
      }
    });
  }

  test('weather and bookmaker odds can be null', () {
    final m = MatchPrediction.fromJson(
      matchJson()
        ..['weather'] = <String, dynamic>{
          'temp': null,
          'precip': null,
          'wind': null,
        }
        ..['bookmaker_probabilities'] = null,
    );
    expect(m.weather.temperatureC, isNull);
    expect(m.weather.rainMm, isNull);
    expect(m.weather.windKmh, isNull);
    expect(m.bookmakerProbabilities, isNull);
  });

  test('reads whole numbers as doubles and the long "low" label', () {
    final m = MatchPrediction.fromJson(
      matchJson()
        ..['expected_goals'] = <String, dynamic>{'home': 1, 'away': 2}
        ..['confidence'] = 'low (close match)',
    );
    expect(m.expectedGoals.home, 1.0);
    expect(m.confidence, Confidence.low);
  });

  test('rejects a kickoff without a timezone', () {
    expect(
      () => MatchPrediction.fromJson(
        matchJson()..['kickoff'] = '2026-12-12T15:00:00',
      ),
      throwsFormatException,
    );
  });

  test('a missing field is a FormatException', () {
    expect(
      () => PredictionsFile.fromJson(fileJson([matchJson()..remove('home')])),
      throwsFormatException,
    );
  });

  test('percentages always add up to 100', () {
    for (final p in const [
      OutcomeProbabilities(home: 0.335, draw: 0.335, away: 0.33),
      OutcomeProbabilities(home: 1 / 3, draw: 1 / 3, away: 1 / 3),
      OutcomeProbabilities(home: 0.2868, draw: 0.2587, away: 0.4545),
    ]) {
      final pct = p.percentages;
      expect(pct.home + pct.draw + pct.away, 100);
    }
  });
}

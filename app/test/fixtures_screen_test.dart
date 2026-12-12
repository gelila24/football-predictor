import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:football_predictor/data/models.dart';
import 'package:football_predictor/data/predictions_repository.dart';
import 'package:football_predictor/data/providers.dart';
import 'package:football_predictor/fixtures/fixture_days.dart';
import 'package:football_predictor/main.dart';

import 'support.dart';

/// Local times, so the tests pass in any timezone.
String at(int day, int hour) =>
    DateTime(2026, 12, day, hour).toUtc().toIso8601String();

void main() {
  final now = DateTime(2026, 12, 12, 16);

  Future<void> pump(
    WidgetTester tester,
    Future<LoadedPredictions> Function() load,
  ) async {
    await tester.pumpWidget(
      ProviderScope(
        retry: (_, _) => null,
        overrides: [
          clockProvider.overrideWithValue(() => now),
          predictionsProvider.overrideWith((ref) => load()),
        ],
        child: const FootballPredictorApp(),
      ),
    );
    await tester.pumpAndSettle();
  }

  LoadedPredictions loaded(
    List<Map<String, dynamic>> matches, [
    PredictionsSource source = PredictionsSource.network,
  ]) => LoadedPredictions(PredictionsFile.fromJson(fileJson(matches)), source);

  test('groups by day in kickoff order and drops finished matches', () {
    final file = loaded([
      matchJson(kickoff: at(14, 20), home: 'Hull'),
      matchJson(kickoff: at(12, 17), home: 'Man City'),
      matchJson(kickoff: at(12, 15), home: 'Fulham'),
      matchJson(kickoff: at(12, 13), home: 'Finished'),
    ]).file;
    final days = upcomingByDay(file.predictions, now);
    expect(days.map((d) => d.matches.map((m) => m.home).toList()), [
      ['Fulham', 'Man City'],
      ['Hull'],
    ]);
    expect(dayLabel(days[0].date, now), 'Today');
    expect(dayLabel(DateTime(2026, 12, 13), now), 'Tomorrow');
    expect(dayLabel(days[1].date, now), 'Monday 14 December');
  });

  testWidgets('shows fixtures with percentages and confidence', (tester) async {
    await pump(tester, () async => loaded([matchJson(kickoff: at(12, 17))]));
    expect(find.text('Premier League'), findsOneWidget);
    expect(find.text('Today'), findsOneWidget);
    expect(find.text('17:00'), findsOneWidget);
    expect(find.text('Fulham'), findsOneWidget);
    expect(find.text('Home 33%'), findsOneWidget);
    expect(find.text('Draw 27%'), findsOneWidget);
    expect(find.text('Away 40%'), findsOneWidget);
    expect(find.text('Medium confidence'), findsOneWidget);
    expect(find.text('Probabilities, not guarantees.'), findsOneWidget);
  });

  testWidgets('says when there are no upcoming matches', (tester) async {
    await pump(tester, () async => loaded([matchJson(kickoff: at(10, 15))]));
    expect(find.text('No upcoming matches'), findsOneWidget);
  });

  testWidgets('says when it is showing a saved copy', (tester) async {
    await pump(
      tester,
      () async =>
          loaded([matchJson(kickoff: at(12, 17))], PredictionsSource.cache),
    );
    expect(find.textContaining('last saved copy'), findsOneWidget);
  });

  testWidgets('recovers from a load error', (tester) async {
    var broken = true;
    await pump(tester, () async {
      if (broken) throw const FormatException('bad');
      return loaded([matchJson(kickoff: at(12, 17))]);
    });
    expect(find.text("Predictions couldn't be loaded."), findsOneWidget);
    broken = false;
    await tester.tap(find.text('Try again'));
    await tester.pumpAndSettle();
    expect(find.text('Fulham'), findsOneWidget);
  });

  testWidgets('fits a small phone with large text', (tester) async {
    tester.view.physicalSize = const Size(320, 640);
    tester.view.devicePixelRatio = 1;
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.view.reset);
    addTearDown(tester.platformDispatcher.clearAllTestValues);
    await pump(
      tester,
      () async => loaded([
        matchJson(
          kickoff: at(12, 17),
          home: 'Sheffield United',
          away: 'Middlesbrough',
        ),
      ]),
    );
    expect(tester.takeException(), isNull);
  });
}

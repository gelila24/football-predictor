import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:football_predictor/data/models.dart';
import 'package:football_predictor/data/predictions_repository.dart';
import 'package:football_predictor/data/providers.dart';
import 'package:football_predictor/main.dart';
import 'package:football_predictor/match/match_detail_screen.dart';

import 'support.dart';

void main() {
  /// Opens the app on one match and taps it.
  Future<void> openDetail(
    WidgetTester tester,
    Map<String, dynamic> match, {
    Size size = const Size(400, 2400),
  }) async {
    tester.view.physicalSize = size;
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final loaded = LoadedPredictions(
      PredictionsFile.fromJson(fileJson([match])),
      PredictionsSource.network,
    );
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          clockProvider.overrideWithValue(() => DateTime.utc(2026, 12, 12, 12)),
          predictionsProvider.overrideWith((ref) async => loaded),
        ],
        child: const FootballPredictorApp(),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text(match['home'] as String));
    await tester.pumpAndSettle();
  }

  testWidgets('tapping a match shows its full prediction', (tester) async {
    await openDetail(tester, matchJson());
    expect(find.text('Match prediction'), findsOneWidget);
    expect(find.text('1.2'), findsOneWidget); // expected goals
    expect(find.text('1.4'), findsOneWidget);
    expect(find.text('1–1'), findsOneWidget);
    expect(find.text('13%'), findsOneWidget);
    expect(find.text('3 or more goals'), findsOneWidget);
    expect(find.text('46%'), findsOneWidget);
    expect(find.text('Home advantage'), findsOneWidget);
    expect(find.text('Favours Fulham'), findsOneWidget);
    expect(find.text('7°C, no rain, wind 3 km/h'), findsOneWidget);
    expect(find.text('Probabilities, not guarantees.'), findsOneWidget);

    await tester.pageBack();
    await tester.pumpAndSettle();
    expect(find.text('Premier League'), findsOneWidget);
  });

  testWidgets('handles factors that favour neither team', (tester) async {
    await openDetail(
      tester,
      matchJson()
        ..['factors'] = [
          {'factor': 'Weather', 'favours': 'fewer goals', 'detail': 'Windy'},
          {
            'factor': 'Model vs bookmakers',
            'favours': '-',
            'detail': 'Differs',
          },
        ],
    );
    expect(find.text('Suggests fewer goals'), findsOneWidget);
    expect(find.text('Model vs bookmakers'), findsOneWidget);
    expect(find.textContaining('Favours'), findsNothing);
  });

  test('weather label skips missing values', () {
    expect(weatherLabel(const Weather()), 'No forecast available.');
    expect(weatherLabel(const Weather(rainMm: 0)), 'No rain');
    expect(
      weatherLabel(const Weather(temperatureC: -0.3, rainMm: 2.14)),
      '0°C, 2.1 mm rain',
    );
  });

  testWidgets('fits a small phone with large text', (tester) async {
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.platformDispatcher.clearAllTestValues);
    await openDetail(
      tester,
      matchJson(home: 'Sheffield United', away: 'Middlesbrough'),
      size: const Size(320, 6000),
    );
    expect(find.text('Weather at kickoff'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}

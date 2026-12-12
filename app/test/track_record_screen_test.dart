import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:football_predictor/data/models.dart';
import 'package:football_predictor/data/predictions_repository.dart';
import 'package:football_predictor/data/providers.dart';
import 'package:football_predictor/main.dart';

import 'support.dart';

void main() {
  Future<void> openTrackRecord(
    WidgetTester tester,
    Map<String, dynamic> file, {
    Size size = const Size(400, 2400),
  }) async {
    tester.view.physicalSize = size;
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final loaded = LoadedPredictions(
      PredictionsFile.fromJson(file),
      PredictionsSource.network,
    );
    await tester.pumpWidget(
      ProviderScope(
        overrides: [predictionsProvider.overrideWith((ref) async => loaded)],
        child: const FootballPredictorApp(),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('Track record'));
    await tester.pumpAndSettle();
  }

  testWidgets('compares us with bookmakers and the baseline', (tester) async {
    await openTrackRecord(tester, fileJson([matchJson()]));
    expect(find.text('51% correct'), findsOneWidget);
    expect(
      find.textContaining('900 past Premier League matches'),
      findsOneWidget,
    );
    expect(find.text('49%'), findsOneWidget);
    expect(find.text('42%'), findsOneWidget);
    expect(find.text('57%'), findsOneWidget); // we said
    expect(find.text('52%'), findsOneWidget); // it happened
    expect(find.text('2025/26'), findsOneWidget);
    expect(find.text('53%'), findsOneWidget);
    expect(find.text('1.002'), findsOneWidget);
  });

  testWidgets('leaves bookmakers out when there were no odds', (tester) async {
    final file = fileJson([matchJson()]);
    (file['model_track_record'] as Map<String, dynamic>)['bookmakers'] = null;
    await openTrackRecord(tester, file);
    expect(find.text('51% correct'), findsOneWidget);
    expect(find.text('Bookmaker odds alone'), findsNothing);
  });

  testWidgets('fits a small phone with large text', (tester) async {
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.platformDispatcher.clearAllTestValues);
    await openTrackRecord(
      tester,
      fileJson([matchJson()]),
      size: const Size(320, 6000),
    );
    expect(tester.takeException(), isNull);
  });
}

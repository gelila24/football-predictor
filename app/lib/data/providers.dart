import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import 'predictions_repository.dart';

/// Where the daily GitHub Action publishes predictions.json. Override it with
/// `--dart-define=PREDICTIONS_URL=...`; empty means the bundled copy only.
const _predictionsUrl = String.fromEnvironment(
  'PREDICTIONS_URL',
  defaultValue: 'https://raw.githubusercontent.com/gelila24/football-predictor/main/output/predictions.json',
);

final repositoryProvider = Provider<PredictionsRepository>((ref) {
  final client = http.Client();
  ref.onDispose(client.close);
  return PredictionsRepository(
    client: client,
    preferences: SharedPreferencesAsync(),
    url: _predictionsUrl.isEmpty ? null : Uri.parse(_predictionsUrl),
  );
});

final predictionsProvider = FutureProvider<LoadedPredictions>(
  (ref) => ref.watch(repositoryProvider).load(),
);

/// The current time, overridable in tests.
final clockProvider = Provider<DateTime Function()>((ref) => DateTime.now);

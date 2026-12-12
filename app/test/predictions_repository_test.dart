import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:football_predictor/data/predictions_repository.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:shared_preferences_platform_interface/in_memory_shared_preferences_async.dart';
import 'package:shared_preferences_platform_interface/shared_preferences_async_platform_interface.dart';

import 'support.dart';

class _Bundle extends CachingAssetBundle {
  @override
  Future<ByteData> load(String key) async => ByteData.sublistView(
    utf8.encode(jsonEncode(fileJson([matchJson()], league: 'Bundled'))),
  );
}

void main() {
  final url = Uri.parse('https://example.com/predictions.json');

  setUp(() {
    SharedPreferencesAsyncPlatform.instance =
        InMemorySharedPreferencesAsync.empty();
  });

  PredictionsRepository repo(MockClientHandler handler, {bool remote = true}) =>
      PredictionsRepository(
        client: MockClient(handler),
        preferences: SharedPreferencesAsync(),
        url: remote ? url : null,
        bundle: _Bundle(),
      );

  Future<http.Response> ok(http.Request _) async =>
      http.Response(jsonEncode(fileJson([matchJson()], league: 'Live')), 200);
  Future<http.Response> offline(http.Request _) async =>
      throw http.ClientException('offline');

  test('uses the bundled copy when no URL is set', () async {
    final r = await repo(
      (_) => fail('must not use the network'),
      remote: false,
    ).load();
    expect(r.source, PredictionsSource.bundled);
  });

  test('downloads, then serves the saved copy when offline', () async {
    final live = await repo(ok).load();
    expect(live.source, PredictionsSource.network);
    final saved = await repo(offline).load();
    expect(saved.source, PredictionsSource.cache);
    expect(saved.file.league, 'Live');
  });

  test('a broken download does not replace the saved copy', () async {
    await repo(ok).load();
    for (final body in ['{"league": "Broken"}', '<html>', '[]']) {
      final r = await repo((_) async => http.Response(body, 200)).load();
      expect(r.source, PredictionsSource.cache);
      expect(r.file.league, 'Live');
    }
  });

  test('falls back to the bundled copy with no saved copy', () async {
    final r = await repo((_) async => http.Response('', 404)).load();
    expect(r.source, PredictionsSource.bundled);
    expect(r.file.league, 'Bundled');
  });
}

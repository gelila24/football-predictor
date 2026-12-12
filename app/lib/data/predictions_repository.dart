import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import 'models.dart';

enum PredictionsSource {
  /// Downloaded just now.
  network,

  /// The last good download, used because the network failed.
  cache,

  /// The copy shipped inside the app.
  bundled,
}

class LoadedPredictions {
  const LoadedPredictions(this.file, this.source);

  final PredictionsFile file;
  final PredictionsSource source;
}

/// Loads the published predictions.json. The app never calls the data APIs.
///
/// With a [url]: network, then the last good download, then the bundled copy.
/// Without one: the bundled copy only.
class PredictionsRepository {
  PredictionsRepository({
    required this.client,
    required this.preferences,
    this.url,
    AssetBundle? bundle,
    this.timeout = const Duration(seconds: 15),
  }) : bundle = bundle ?? rootBundle;

  static const assetPath = 'assets/predictions.json';
  static const cacheKey = 'predictions_json';

  final http.Client client;
  final SharedPreferencesAsync preferences;
  final Uri? url;
  final AssetBundle bundle;
  final Duration timeout;

  Future<LoadedPredictions> load() async {
    final url = this.url;
    if (url != null) {
      try {
        return LoadedPredictions(
          await _download(url),
          PredictionsSource.network,
        );
      } on Exception catch (e) {
        debugPrint('Predictions download failed: $e');
      }
      final cached = await _readCache();
      if (cached != null) {
        return LoadedPredictions(cached, PredictionsSource.cache);
      }
    }
    final text = await bundle.loadString(assetPath, cache: false);
    return LoadedPredictions(_parse(text), PredictionsSource.bundled);
  }

  Future<PredictionsFile> _download(Uri url) async {
    final response = await client.get(url).timeout(timeout);
    if (response.statusCode != 200) {
      throw http.ClientException('HTTP ${response.statusCode}', url);
    }
    final text = utf8.decode(response.bodyBytes);
    final file = _parse(text); // only cache files that parse
    try {
      await preferences.setString(cacheKey, text);
    } on Exception catch (e) {
      debugPrint('Could not cache predictions: $e');
    }
    return file;
  }

  Future<PredictionsFile?> _readCache() async {
    try {
      final text = await preferences.getString(cacheKey);
      return text == null ? null : _parse(text);
    } on Exception catch (e) {
      debugPrint('Cached predictions unusable: $e');
      return null;
    }
  }

  static PredictionsFile _parse(String text) {
    final json = jsonDecode(text);
    if (json is! Map<String, dynamic>) {
      throw const FormatException('predictions.json is not a JSON object');
    }
    return PredictionsFile.fromJson(json);
  }
}

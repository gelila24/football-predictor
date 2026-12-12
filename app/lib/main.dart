import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import 'home_screen.dart';
import 'theme.dart';

void main() {
  runApp(
    // The repository already falls back to saved data, so no automatic retries.
    ProviderScope(retry: (_, _) => null, child: const FootballPredictorApp()),
  );
}

class FootballPredictorApp extends StatelessWidget {
  const FootballPredictorApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'Football Predictor',
    theme: appTheme(Brightness.light),
    darkTheme: appTheme(Brightness.dark),
    home: const HomeScreen(),
  );
}

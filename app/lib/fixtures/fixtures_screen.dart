import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../data/predictions_repository.dart';
import '../data/providers.dart';
import '../match/match_detail_screen.dart';
import '../widgets/predictions_page.dart';
import 'fixture_card.dart';
import 'fixture_days.dart';

class FixturesScreen extends ConsumerWidget {
  const FixturesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final now = ref.watch(clockProvider);
    return PredictionsPage(
      title: (loaded) => loaded?.file.league ?? 'Fixtures',
      children: (loaded) => _fixtures(context, loaded, now()),
    );
  }

  List<Widget> _fixtures(
    BuildContext context,
    LoadedPredictions loaded,
    DateTime now,
  ) {
    final theme = Theme.of(context);
    final muted = theme.textTheme.bodySmall?.copyWith(
      color: theme.colorScheme.onSurfaceVariant,
    );
    final file = loaded.file;
    final days = upcomingByDay(file.predictions, now);
    final updated = updatedLabel(file.generatedAt);

    return [
      Text(
        loaded.source == PredictionsSource.cache
            ? "$updated. Couldn't refresh, showing the last saved copy."
            : updated,
        style: muted,
      ),
      if (days.isEmpty)
        Padding(
          padding: const EdgeInsets.symmetric(vertical: 48),
          child: Column(
            children: [
              Text('No upcoming matches', style: theme.textTheme.titleMedium),
              const SizedBox(height: 8),
              const Text(
                'Predictions appear a few days before each round.',
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      for (final day in days) ...[
        Padding(
          padding: const EdgeInsets.only(top: 20, bottom: 8),
          child: Semantics(
            header: true,
            child: Text(
              dayLabel(day.date, now),
              style: theme.textTheme.titleMedium,
            ),
          ),
        ),
        for (final match in day.matches)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: FixtureCard(
              match: match,
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => MatchDetailScreen(
                    match: match,
                    disclaimer: file.disclaimer,
                  ),
                ),
              ),
            ),
          ),
      ],
      Padding(
        padding: const EdgeInsets.only(top: 8),
        child: Text(file.disclaimer, style: muted),
      ),
    ];
  }
}

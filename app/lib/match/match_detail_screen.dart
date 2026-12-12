import 'package:material_ui/material_ui.dart';

import '../data/models.dart';
import '../fixtures/fixture_days.dart';
import '../fixtures/probability_bar.dart';
import '../theme.dart';
import '../widgets/readable_list.dart';
import '../widgets/section.dart';

class MatchDetailScreen extends StatelessWidget {
  const MatchDetailScreen({
    super.key,
    required this.match,
    required this.disclaimer,
  });

  final MatchPrediction match;
  final String disclaimer;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final muted = theme.textTheme.bodyMedium?.copyWith(
      color: theme.colorScheme.onSurfaceVariant,
    );
    final markets = match.markets;
    return Scaffold(
      appBar: AppBar(title: const Text('Match prediction')),
      body: SafeArea(
        child: ReadableList(
          children: [
            Text(kickoffLabel(match.kickoff), style: muted),
            const SizedBox(height: 12),
            _TeamsAndGoals(match),
            const SizedBox(height: 20),
            ProbabilityBar(
              probabilities: match.probabilities,
              mostLikely: match.mostLikely,
            ),
            const SizedBox(height: 12),
            Text(match.confidence.label, style: muted),
            Section(
              title: 'Why?',
              children: [
                for (final factor in match.factors)
                  _FactorRow(factor: factor, match: match),
              ],
            ),
            Section(
              title: 'Most likely scores',
              children: [
                for (final line in markets.topScorelines)
                  ValueRow(
                    label: line.score.replaceAll('-', '–'),
                    value: percentLabel(line.probability),
                  ),
              ],
            ),
            Section(
              title: 'Goals',
              children: [
                ValueRow(
                  label: '2 or more goals',
                  value: percentLabel(markets.over15),
                ),
                ValueRow(
                  label: '3 or more goals',
                  value: percentLabel(markets.over25),
                ),
                ValueRow(
                  label: '4 or more goals',
                  value: percentLabel(markets.over35),
                ),
                ValueRow(
                  label: 'Both teams score',
                  value: percentLabel(markets.bothTeamsToScore),
                ),
                ValueRow(
                  label: '${match.home} keep a clean sheet',
                  value: percentLabel(markets.homeCleanSheet),
                ),
                ValueRow(
                  label: '${match.away} keep a clean sheet',
                  value: percentLabel(markets.awayCleanSheet),
                ),
              ],
            ),
            Section(
              title: 'Weather at kickoff',
              children: [Text(weatherLabel(match.weather))],
            ),
            const SizedBox(height: 28),
            Text(
              disclaimer,
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// For example "7°C, no rain, wind 3 km/h". Skips values with no forecast.
String weatherLabel(Weather weather) {
  final rain = weather.rainMm;
  final parts = [
    if (weather.temperatureC case final t?) '${_whole(t)}°C',
    if (rain != null)
      rain > 0 ? '${rain.toStringAsFixed(1)} mm rain' : 'no rain',
    if (weather.windKmh case final w?) 'wind ${_whole(w)} km/h',
  ];
  if (parts.isEmpty) return 'No forecast available.';
  final text = parts.join(', ');
  return text[0].toUpperCase() + text.substring(1);
}

/// `round()` returns an int, so -0.3 reads "0" and never "-0".
int _whole(double value) => value.round();

class _TeamsAndGoals extends StatelessWidget {
  const _TeamsAndGoals(this.match);

  final MatchPrediction match;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Align(
          alignment: AlignmentDirectional.centerEnd,
          child: Text(
            'Expected goals',
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
        ),
        _team(theme, match.home, match.expectedGoals.home),
        const SizedBox(height: 4),
        _team(theme, match.away, match.expectedGoals.away),
      ],
    );
  }

  Widget _team(ThemeData theme, String name, double goals) => MergeSemantics(
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.baseline,
      textBaseline: TextBaseline.alphabetic,
      children: [
        Expanded(
          child: Text(
            name,
            style: theme.textTheme.headlineSmall?.copyWith(
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
        const SizedBox(width: 16),
        Text(
          goals.toStringAsFixed(1),
          style: theme.textTheme.headlineSmall?.copyWith(
            fontFeatures: const [FontFeature.tabularFigures()],
          ),
        ),
      ],
    ),
  );
}

class _FactorRow extends StatelessWidget {
  const _FactorRow({required this.factor, required this.match});

  final Factor factor;
  final MatchPrediction match;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.extension<OutcomeColors>()!;
    final (String? favours, Color color) = switch (factor.favours) {
      final f when f == match.home => ('Favours $f', colors.home),
      final f when f == match.away => ('Favours $f', colors.away),
      '-' => (null, colors.draw),
      final f => ('Suggests $f', colors.draw),
    };
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: MergeSemantics(
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.only(top: 6),
              child: DecoratedBox(
                decoration: BoxDecoration(color: color, shape: BoxShape.circle),
                child: const SizedBox.square(dimension: 10),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    factor.name,
                    style: theme.textTheme.bodyLarge?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  if (favours != null) Text(favours),
                  Text(
                    factor.detail,
                    style: theme.textTheme.bodyMedium?.copyWith(
                      color: theme.colorScheme.onSurfaceVariant,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

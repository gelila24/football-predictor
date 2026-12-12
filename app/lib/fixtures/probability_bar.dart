import 'package:material_ui/material_ui.dart';

import '../data/models.dart';
import '../theme.dart';

/// Home / draw / away split, with a labelled percentage under each end.
class ProbabilityBar extends StatelessWidget {
  const ProbabilityBar({
    super.key,
    required this.probabilities,
    required this.mostLikely,
  });

  final OutcomeProbabilities probabilities;
  final Outcome mostLikely;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).extension<OutcomeColors>()!;
    final pct = probabilities.percentages;
    return Semantics(
      label:
          'Home win ${pct.home} percent, draw ${pct.draw} percent, '
          'away win ${pct.away} percent',
      excludeSemantics: true,
      child: Column(
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: SizedBox(
              height: 8,
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                spacing: 2,
                children: [
                  _segment(probabilities.home, colors.home),
                  _segment(probabilities.draw, colors.draw),
                  _segment(probabilities.away, colors.away),
                ],
              ),
            ),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              _label(context, 'Home', pct.home, Outcome.home, TextAlign.start),
              _label(context, 'Draw', pct.draw, Outcome.draw, TextAlign.center),
              _label(context, 'Away', pct.away, Outcome.away, TextAlign.end),
            ],
          ),
        ],
      ),
    );
  }

  Widget _segment(double probability, Color color) => Expanded(
    flex: (probability * 1000).round().clamp(1, 1000),
    child: ColoredBox(color: color),
  );

  Widget _label(
    BuildContext context,
    String name,
    int percent,
    Outcome outcome,
    TextAlign align,
  ) {
    final theme = Theme.of(context);
    final leading = outcome == mostLikely;
    return Expanded(
      child: Text(
        '$name $percent%',
        textAlign: align,
        style: theme.textTheme.bodyMedium?.copyWith(
          fontWeight: leading ? FontWeight.w700 : FontWeight.w400,
          color: leading
              ? theme.colorScheme.onSurface
              : theme.colorScheme.onSurfaceVariant,
        ),
      ),
    );
  }
}

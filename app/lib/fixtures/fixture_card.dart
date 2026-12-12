import 'package:material_ui/material_ui.dart';

import '../data/models.dart';
import 'fixture_days.dart';
import 'probability_bar.dart';

class FixtureCard extends StatelessWidget {
  const FixtureCard({super.key, required this.match, required this.onTap});

  final MatchPrediction match;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final muted = theme.textTheme.bodyMedium?.copyWith(
      color: theme.colorScheme.onSurfaceVariant,
    );
    final team = theme.textTheme.titleMedium?.copyWith(
      fontWeight: FontWeight.w600,
    );
    return Card.outlined(
      margin: EdgeInsets.zero,
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Wrap(
                alignment: WrapAlignment.spaceBetween,
                spacing: 12,
                children: [
                  Text(timeLabel(match.kickoff), style: muted),
                  Text(match.confidence.label, style: muted),
                ],
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  Expanded(child: Text(match.home, style: team)),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 12),
                    child: Text('v', style: muted),
                  ),
                  Expanded(
                    child: Text(
                      match.away,
                      style: team,
                      textAlign: TextAlign.end,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              ProbabilityBar(
                probabilities: match.probabilities,
                mostLikely: match.mostLikely,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

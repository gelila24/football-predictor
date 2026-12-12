import 'package:material_ui/material_ui.dart';

import '../data/models.dart';
import '../widgets/predictions_page.dart';
import '../widgets/section.dart';

class TrackRecordScreen extends StatelessWidget {
  const TrackRecordScreen({super.key});

  @override
  Widget build(BuildContext context) => PredictionsPage(
    title: (_) => 'Track record',
    children: (loaded) => _content(context, loaded.file),
  );

  List<Widget> _content(BuildContext context, PredictionsFile file) {
    final theme = Theme.of(context);
    final muted = theme.textTheme.bodyMedium?.copyWith(
      color: theme.colorScheme.onSurfaceVariant,
    );
    final record = file.trackRecord;
    final ours = record.model;
    final bookmakers = record.bookmakers;
    final baseline = record.mostCommonResult;

    return [
      Text(
        '${percentLabel(ours.accuracy)} correct',
        style: theme.textTheme.headlineMedium?.copyWith(
          fontWeight: FontWeight.w600,
        ),
      ),
      const SizedBox(height: 8),
      Text(
        'How often the most likely result (home win, draw or away win) was '
        'right across ${ours.matches} past ${file.league} matches.',
      ),
      const SizedBox(height: 8),
      Text(
        'This is a test on past seasons, using only what was known before each '
        'season or match. It is not a log of predictions shown in this app.',
        style: muted,
      ),
      Section(
        title: 'Correct results compared',
        children: [
          ValueRow(label: 'This app', value: percentLabel(ours.accuracy)),
          if (bookmakers != null)
            ValueRow(
              label: 'Bookmaker odds alone',
              value: percentLabel(bookmakers.accuracy),
            ),
          ValueRow(
            label: 'Always picking the most common result',
            value: percentLabel(baseline.accuracy),
          ),
        ],
      ),
      Section(
        title: 'Do the percentages hold up?',
        children: [
          Text(
            'If we give something a 60% chance, it should happen about 60% of '
            'the time. Groups with few predictions are less certain.',
            style: muted,
          ),
          const SizedBox(height: 8),
          _ReliabilityTable(record.reliability),
        ],
      ),
      Section(
        title: 'Season by season',
        children: [
          for (final season in record.seasons)
            ValueRow(
              label: season.season,
              note: '${season.matches} matches',
              value: percentLabel(season.accuracy),
            ),
        ],
      ),
      Section(
        title: 'Prediction error (log loss)',
        children: [
          Text(
            'Lower is better. Being confident and wrong costs the most.',
            style: muted,
          ),
          const SizedBox(height: 8),
          ValueRow(label: 'This app', value: ours.logLoss.toStringAsFixed(3)),
          if (bookmakers != null)
            ValueRow(
              label: 'Bookmaker odds alone',
              value: bookmakers.logLoss.toStringAsFixed(3),
            ),
          ValueRow(
            label: 'Same average chances for every match',
            value: baseline.logLoss.toStringAsFixed(3),
          ),
        ],
      ),
      const SizedBox(height: 28),
      Text(
        file.disclaimer,
        style: theme.textTheme.bodySmall?.copyWith(
          color: theme.colorScheme.onSurfaceVariant,
        ),
      ),
    ];
  }
}

class _ReliabilityTable extends StatelessWidget {
  const _ReliabilityTable(this.rows);

  final List<ReliabilityBucket> rows;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final header = theme.textTheme.bodySmall?.copyWith(
      color: theme.colorScheme.onSurfaceVariant,
    );
    final value = theme.textTheme.bodyLarge?.copyWith(
      fontFeatures: const [FontFeature.tabularFigures()],
    );
    return Table(
      defaultVerticalAlignment: TableCellVerticalAlignment.middle,
      children: [
        TableRow(
          children: [
            _cell('We said', header, TextAlign.start),
            _cell('It happened', header, TextAlign.end),
            _cell('Predictions', header, TextAlign.end),
          ],
        ),
        for (final row in rows)
          TableRow(
            children: [
              _cell(percentLabel(row.predicted), value, TextAlign.start),
              _cell(
                percentLabel(row.actual),
                value?.copyWith(fontWeight: FontWeight.w600),
                TextAlign.end,
              ),
              _cell('${row.count}', value, TextAlign.end),
            ],
          ),
      ],
    );
  }

  Widget _cell(String text, TextStyle? style, TextAlign align) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 6),
    child: Text(text, style: style, textAlign: align),
  );
}

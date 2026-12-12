import 'package:intl/intl.dart';

import '../data/models.dart';

/// How long a match stays listed after kickoff. Same window as the engine.
const matchWindow = Duration(hours: 2);

class FixtureDay {
  const FixtureDay(this.date, this.matches);

  /// Midnight, in the viewer's local time.
  final DateTime date;
  final List<MatchPrediction> matches;
}

/// Matches that aren't over yet, in kickoff order, grouped by local day.
List<FixtureDay> upcomingByDay(List<MatchPrediction> matches, DateTime now) {
  final upcoming =
      matches.where((m) => m.kickoff.add(matchWindow).isAfter(now)).toList()
        ..sort((a, b) => a.kickoff.compareTo(b.kickoff));
  final days = <DateTime, List<MatchPrediction>>{};
  for (final match in upcoming) {
    days.putIfAbsent(_dateOnly(match.kickoff.toLocal()), () => []).add(match);
  }
  return [for (final e in days.entries) FixtureDay(e.key, e.value)];
}

String dayLabel(DateTime date, DateTime now) {
  final today = _dateOnly(now.toLocal());
  if (date == today) return 'Today';
  if (date == DateTime(today.year, today.month, today.day + 1)) {
    return 'Tomorrow';
  }
  return DateFormat('EEEE d MMMM').format(date);
}

String timeLabel(DateTime time) => DateFormat.Hm().format(time.toLocal());

String kickoffLabel(DateTime kickoff) =>
    DateFormat('EEEE d MMMM, HH:mm').format(kickoff.toLocal());

String updatedLabel(DateTime generatedAt) =>
    'Updated ${DateFormat('d MMM, HH:mm').format(generatedAt.toLocal())}';

DateTime _dateOnly(DateTime t) => DateTime(t.year, t.month, t.day);
